import json
import logging
import os
from typing import Any
from PIL import Image

logger = logging.getLogger(__name__)


class ComfyUIParserService:
    """Извлекает параметры генерации из Parameters-json или графа метаданных ComfyUI."""

    @classmethod
    def extract(cls, img: Image.Image) -> dict[str, Any]:
        try:
            available_keys = list(img.info.keys()) if img.info else []
            logger.debug("Available PNG/metadata keys: %s", available_keys)

            # 1. Приоритет: готовый JSON в чанке Parameters-json
            params_json_str = img.info.get("Parameters-json") or img.info.get(
                "parameters-json"
            )
            if isinstance(params_json_str, str) and params_json_str.strip():
                logger.debug("Chunk 'Parameters-json' found. Parsing JSON...")
                parsed = cls._parse_parameters_json(params_json_str)
                if parsed:
                    logger.debug(
                        "Successfully extracted metadata from 'Parameters-json'."
                    )
                    return parsed
                logger.debug(
                    "Chunk 'Parameters-json' was empty or invalid, falling back to 'prompt'."
                )
            else:
                logger.debug("Chunk 'Parameters-json' not found.")

            # 2. Фоллбэк: нативный граф нод ComfyUI
            prompt_json_str = img.info.get("prompt")
            if not prompt_json_str:
                logger.debug(
                    "Chunk 'prompt' not found. No generation metadata available."
                )
                return {}

            logger.debug("Chunk 'prompt' found. Parsing ComfyUI node graph...")
            data = json.loads(prompt_json_str)
            if not isinstance(data, dict):
                logger.debug("Chunk 'prompt' is not a valid JSON object.")
                return {}

            parsed_graph = cls._parse_comfy_graph(data)
            logger.debug("Successfully extracted metadata from ComfyUI graph.")
            return parsed_graph

        except Exception as e:
            logger.warning("Failed to parse metadata: %s", e)
            return {}

    @classmethod
    def _parse_parameters_json(cls, raw_json: str) -> dict[str, Any]:
        try:
            meta = json.loads(raw_json)
            if not isinstance(meta, dict):
                return {}

            params: dict[str, Any] = {}

            if meta.get("PositivePrompt"):
                params["positive_prompt"] = (
                    str(meta["PositivePrompt"]).replace("\r\n", "\n").strip()
                )
            if meta.get("NegativePrompt"):
                params["negative_prompt"] = (
                    str(meta["NegativePrompt"]).replace("\r\n", "\n").strip()
                )
            if meta.get("Seed") is not None:
                params["seed"] = meta["Seed"]
            if meta.get("Steps") is not None:
                params["steps"] = meta["Steps"]
            if meta.get("CfgScale") is not None:
                params["cfg_scale"] = meta["CfgScale"]
            if meta.get("ModelName"):
                params["model_name"] = cls._clean_model_name(str(meta["ModelName"]))

            return params
        except Exception as e:
            logger.debug("Failed to parse Parameters-json: %s", e)
            return {}

    @classmethod
    def _parse_comfy_graph(cls, data: dict[str, Any]) -> dict[str, Any]:
        params: dict[str, Any] = {}

        sampler_id, sampler_node = cls._find_primary_sampler(data)
        if sampler_node:
            logger.debug(
                "Primary sampler found: node_id=%s, class_type=%s",
                sampler_id,
                sampler_node.get("class_type"),
            )
            inputs = sampler_node.get("inputs", {})
            params["seed"] = cls._resolve_scalar(
                data, inputs.get("seed") or inputs.get("noise_seed")
            )
            params["steps"] = cls._resolve_scalar(data, inputs.get("steps"))
            params["cfg_scale"] = cls._resolve_scalar(data, inputs.get("cfg"))

            pos_texts = cls._collect_prompts(data, inputs.get("positive"))
            neg_texts = cls._collect_prompts(data, inputs.get("negative"))

            if pos_texts:
                params["positive_prompt"] = ", ".join(dict.fromkeys(pos_texts))
            if neg_texts:
                params["negative_prompt"] = ", ".join(dict.fromkeys(neg_texts))

            model_name = cls._trace_model_name(data, inputs.get("model"))
            if model_name:
                params["model_name"] = model_name
        else:
            logger.debug("No primary sampler node found in ComfyUI graph.")

        if not params.get("model_name"):
            for node in data.values():
                class_type = node.get("class_type", "")
                if any(
                    k in class_type
                    for k in (
                        "CheckpointLoader",
                        "UNETLoader",
                        "DiffusionModelLoader",
                    )
                ):
                    inputs = node.get("inputs", {})
                    raw_name = (
                        inputs.get("ckpt_name")
                        or inputs.get("unet_name")
                        or inputs.get("model_name")
                    )
                    if isinstance(raw_name, str) and raw_name:
                        params["model_name"] = cls._clean_model_name(raw_name)
                        logger.debug("Fallback model found: %s", params["model_name"])
                        break

        return params

    @staticmethod
    def _find_primary_sampler(
        data: dict[str, Any],
    ) -> tuple[str | None, dict[str, Any] | None]:
        samplers = []
        for node_id, node in data.items():
            class_type = node.get("class_type", "")
            if (
                "Sampler" in class_type
                and "Select" not in class_type
                and "Scheduler" not in class_type
            ):
                is_secondary = any(
                    s in class_type for s in ("Detailer", "Upscale", "Refiner")
                )
                samplers.append((is_secondary, node_id, node))

        if not samplers:
            return None, None

        samplers.sort(key=lambda item: item[0])
        _, best_id, best_node = samplers[0]
        return best_id, best_node

    @classmethod
    def _resolve_scalar(
        cls, data: dict[str, Any], value: Any, visited: set[str] | None = None
    ) -> Any:
        if not isinstance(value, list) or len(value) != 2:
            return value

        visited = visited or set()
        node_id = str(value[0])
        if node_id in visited or node_id not in data:
            return None
        visited.add(node_id)

        inputs = data[node_id].get("inputs", {})
        for key in (
            "value",
            "seed",
            "noise_seed",
            "steps",
            "cfg",
            "int",
            "float",
            "number",
        ):
            if key in inputs:
                return cls._resolve_scalar(data, inputs[key], visited)
        return None

    @classmethod
    def _collect_prompts(
        cls, data: dict[str, Any], link: Any, visited: set[str] | None = None
    ) -> list[str]:
        if not isinstance(link, list) or len(link) != 2:
            return []

        node_id = str(link[0])
        output_slot = link[1]

        visited = visited or set()
        visit_key = f"{node_id}:{output_slot}"
        if visit_key in visited or node_id not in data:
            return []
        visited.add(visit_key)

        node = data[node_id]
        inputs = node.get("inputs", {})
        found_texts: list[str] = []

        for text_key in (
            "text",
            "text_g",
            "text_l",
            "prompt",
            "string",
            "populated_text",
        ):
            val = inputs.get(text_key)
            if isinstance(val, str) and val.strip():
                found_texts.append(val.strip())
            elif isinstance(val, list) and len(val) == 2:
                found_texts.extend(cls._collect_prompts(data, val, visited))

        if "positive" in inputs and "negative" in inputs:
            target_key = "positive" if output_slot == 0 else "negative"
            found_texts.extend(cls._collect_prompts(data, inputs[target_key], visited))
            return found_texts

        for cond_key in (
            "conditioning",
            "conditioning_1",
            "conditioning_2",
            "conditioning_to",
            "conditioning_from",
            "cond",
        ):
            if cond_key in inputs:
                found_texts.extend(
                    cls._collect_prompts(data, inputs[cond_key], visited)
                )

        return found_texts

    @classmethod
    def _trace_model_name(
        cls, data: dict[str, Any], link: Any, visited: set[str] | None = None
    ) -> str | None:
        if not isinstance(link, list) or len(link) != 2:
            return None

        visited = visited or set()
        node_id = str(link[0])
        if node_id in visited or node_id not in data:
            return None
        visited.add(node_id)

        node = data[node_id]
        inputs = node.get("inputs", {})

        for model_key in ("ckpt_name", "unet_name", "model_name"):
            raw_name = inputs.get(model_key)
            if isinstance(raw_name, str) and raw_name:
                return cls._clean_model_name(raw_name)

        if "model" in inputs:
            return cls._trace_model_name(data, inputs["model"], visited)

        return None

    @staticmethod
    def _clean_model_name(raw_name: str) -> str:
        base = os.path.basename(raw_name.replace("\\", "/"))
        for ext in (".safetensors", ".ckpt", ".pt", ".bin", ".gguf"):
            if base.lower().endswith(ext):
                return base[: -len(ext)]
        return base
