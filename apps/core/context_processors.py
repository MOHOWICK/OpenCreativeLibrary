from django.conf import settings


def version_context(request):
    version_file = settings.BASE_DIR / "VERSION"
    version = "dev"

    if version_file.exists():
        try:
            version = version_file.read_text(encoding="utf-8").strip()
        except Exception:
            pass

    return {"APP_VERSION": version}


def changelog_context(request):
    changelog_path = settings.BASE_DIR / "CHANGELOG.md"
    return {
        "changelog_text": (
            changelog_path.read_text(encoding="utf-8")
            if changelog_path.exists()
            else ""
        )
    }
