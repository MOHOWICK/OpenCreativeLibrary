import json
import logging
import os
from typing import Any
from PIL import Image

logger = logging.getLogger(__name__)


class ComfyUIParserService:
    """Извлекает параметры генерации из графа метаданных ComfyUI."""

    @classmethod
    def extract(cls, img: Image.Image) -> dict[str, Any]:
        try:
            prompt_json_str = img.info.get("prompt")
            if not prompt_json_str:
                return {}

            data = json.loads(prompt_json_str)
            if not isinstance(data, dict):
                return {}

            params: dict[str, Any] = {}

            _, sampler_node = cls._find_primary_sampler(data)
            if sampler_node:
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

            # Фоллбэк для модели, если сэмплер кастомный и связь model не раскрутилась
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
                            break

            return params
        except Exception as e:
            logger.warning("Failed to parse ComfyUI metadata: %s", e)
            return {}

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

        visited = visited or set()
        node_id = str(link[0])
        if node_id in visited or node_id not in data:
            return []
        visited.add(node_id)

        node = data[node_id]
        inputs = node.get("inputs", {})
        found_texts: list[str] = []

        for text_key in (
            "text",
            "text_g",
            "text_l",
            "positive",
            "prompt",
            "string",
            "populated_text",
        ):
            val = inputs.get(text_key)
            if isinstance(val, str) and val.strip():
                found_texts.append(val.strip())
            elif isinstance(val, list) and len(val) == 2:
                found_texts.extend(cls._collect_prompts(data, val, visited))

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
