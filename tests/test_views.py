import json
from pathlib import Path

import pytest
from flask import url_for
from flask_frozen import Freezer

from extension_explorer.util import get_extensions
from extension_explorer.views import app
from freeze import freezer

EMPTY_EXTENSIONS_JSON = str(Path(__file__).resolve().parent / "fixtures" / "empty.json")


def test_extensions_json(client):
    response = client.get(url_for("extensions_json"))
    assert response.status_code == 200
    response.close()


def test_home(client):
    response = client.get(url_for("home"))
    assert response.status_code == 200

    assert b"""<meta http-equiv="refresh" content="0;url='/en/'">""" in response.data


def test_lang_home(client):
    response = client.get(url_for("lang_home", lang="en"))
    assert response.status_code == 200


def test_publishers(client):
    response = client.get(url_for("publishers", lang="en"))
    assert response.status_code == 200


def test_users(client):
    response = client.get(url_for("users", lang="en"))
    assert response.status_code == 200


def test_extensions(client):
    response = client.get(url_for("extensions", lang="en"))
    assert response.status_code == 200


def test_extension(client):
    response = client.get(url_for("extension", lang="en", identifier="location"))
    assert response.status_code == 200

    assert b"""<meta http-equiv="refresh" content="0;url='/en/extensions/location/v1.1.3/'">""" in response.data


def test_extension_documentation(client):
    response = client.get(url_for("extension_documentation", lang="en", identifier="location", version="v1.1.3"))
    assert response.status_code == 200

    assert b"Location Data" not in response.data  # first header
    assert b"Communicating the location of proposed or executed contract delivery is important to " in response.data


def test_extension_schema(client):
    response = client.get(url_for("extension_schema", lang="en", identifier="location", version="v1.1.3"))
    assert response.status_code == 200


def test_extension_codelists(client):
    response = client.get(url_for("extension_codelists", lang="en", identifier="location", version="v1.1.3"))
    assert response.status_code == 200


def test_extension_metadata_file(client):
    response = client.get(url_for("extension_metadata_file", lang="en", identifier="location", version="v1.1.3"))
    assert response.status_code == 200


def test_extension_documentation_file(client):
    response = client.get(url_for("extension_documentation_file", lang="en", identifier="location", version="v1.1.3"))
    assert response.status_code == 200


def test_extension_schema_file(client):
    response = client.get(
        url_for(
            "extension_schema_file", lang="en", identifier="location", version="v1.1.3", filename="release-schema.json"
        )
    )
    assert response.status_code == 200


def test_extension_codelist_file(client):
    response = client.get(
        url_for(
            "extension_codelist_file", lang="en", identifier="location", version="v1.1.3", filename="geometryType.csv"
        )
    )
    assert response.status_code == 200


def test_lang_home_404(client):
    response = client.get(url_for("lang_home", lang="nonexistent"))
    assert response.status_code == 404


def test_extension_404(client):
    response = client.get(url_for("extension", lang="en", identifier="nonexistent"))
    assert response.status_code == 404


def test_extension_documentation_404_extension(client):
    response = client.get(url_for("extension_documentation", lang="en", identifier="nonexistent", version="v1.1.3"))
    assert response.status_code == 404


def test_extension_schema_404_extension(client):
    response = client.get(url_for("extension_schema", lang="en", identifier="nonexistent", version="v1.1.3"))
    assert response.status_code == 404


def test_extension_codelists_404_extension(client):
    response = client.get(url_for("extension_codelists", lang="en", identifier="nonexistent", version="v1.1.3"))
    assert response.status_code == 404


def test_extension_documentation_404_version(client):
    response = client.get(url_for("extension_documentation", lang="en", identifier="location", version="nonexistent"))
    assert response.status_code == 404


def test_extension_schema_404_version(client):
    response = client.get(url_for("extension_schema", lang="en", identifier="location", version="nonexistent"))
    assert response.status_code == 404


def test_extension_codelists_404_version(client):
    response = client.get(url_for("extension_codelists", lang="en", identifier="location", version="nonexistent"))
    assert response.status_code == 404


def test_extension_schema_404_no_schema(client, monkeypatch):
    monkeypatch.setenv("EXTENSION_EXPLORER_DATA_FILENAME", EMPTY_EXTENSIONS_JSON)
    response = client.get(url_for("extension_documentation", lang="en", identifier="empty", version="master"))
    assert response.status_code == 200
    response = client.get(url_for("extension_schema", lang="en", identifier="empty", version="master"))
    assert response.status_code == 404


def test_extension_codelists_404_no_codelists(client, monkeypatch):
    monkeypatch.setenv("EXTENSION_EXPLORER_DATA_FILENAME", EMPTY_EXTENSIONS_JSON)
    response = client.get(url_for("extension_documentation", lang="en", identifier="empty", version="master"))
    assert response.status_code == 200
    response = client.get(url_for("extension_codelists", lang="en", identifier="empty", version="master"))
    assert response.status_code == 404


def test_translation(client):
    response = client.get(url_for("lang_home", lang="es"))

    content = response.data.decode("utf-8")

    assert response.status_code == 200
    assert "Página principal" in content
    assert ">Home<" not in content


def test_frozen_translation(tmp_path):
    app.config["FREEZER_DESTINATION"] = str(tmp_path)
    freezer = Freezer(app)

    path = tmp_path / "es" / "index.html"
    for _ in freezer.freeze_yield():
        if path.exists():
            break

    content = path.read_text(encoding="utf-8")

    assert "Página principal" in content
    assert ">Home<" not in content


@pytest.fixture
def release_series_index(monkeypatch, tmp_path):
    versions = {}
    for version in ("master", "v4.5.10", "v4.5.2", "v4.5.99-rc.1", "v4.6.1", "v0.0.0"):
        versions[version] = {
            "id": "example",
            "version": version,
            "date": "",
            "download_url": "https://example.invalid/releases",
            "publisher": {"name": "Example", "url": "https://example.invalid/"},
            "metadata": {},
            "schemas": {"release-schema.json": {"en": {}, "es": {}}},
            "codelists": {},
            "readme": {"en": f"# Example\n\nRelease {version}.", "es": f"# Ejemplo\n\nVersión {version}."},
        }
    index = tmp_path / "releases.json"
    index.write_text(
        json.dumps(
            {
                "example": {
                    "id": "example",
                    "core": False,
                    "name": {"en": "Example", "es": "Ejemplo"},
                    "description": {"en": "", "es": ""},
                    "latest_version": "master",
                    "versions": versions,
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("EXTENSION_EXPLORER_DATA_FILENAME", str(index))
    get_extensions.cache_clear()
    yield
    get_extensions.cache_clear()


@pytest.mark.usefixtures("release_series_index")
@pytest.mark.parametrize(
    ("lang", "minor", "version"),
    [("en", "v4.5", "v4.5.10"), ("es", "v4.5", "v4.5.10"), ("en", "v4.6", "v4.6.1"), ("en", "v0.0", "v0.0.0")],
)
def test_extension_release_series(client, lang, minor, version):
    response = client.get(f"/{lang}/extensions/example/latest/{minor}/")
    target = f"/{lang}/extensions/example/{version}/"

    assert response.status_code == 200
    assert f'<link rel="canonical" href="{target}">'.encode() in response.data
    assert client.get(target).status_code == 200


@pytest.mark.usefixtures("release_series_index")
@pytest.mark.parametrize(
    ("lang", "identifier", "minor"),
    [("en", "example", "v5.0"), ("en", "example", "master"), ("en", "absent", "v4.5"), ("fr", "example", "v4.5")],
)
def test_extension_release_series_404(client, lang, identifier, minor):
    assert client.get(f"/{lang}/extensions/{identifier}/latest/{minor}/").status_code == 404


@pytest.mark.usefixtures("release_series_index")
def test_frozen_extension_release_series(monkeypatch, tmp_path):
    destination = tmp_path / "site"
    monkeypatch.setitem(app.config, "FREEZER_DESTINATION", str(destination))
    pairs = {
        (f"/{lang}/extensions/example/latest/{minor}/", f"/{lang}/extensions/example/{version}/")
        for lang in ("en", "es")
        for minor, version in (("v4.5", "v4.5.10"), ("v4.6", "v4.6.1"), ("v0.0", "v0.0.0"))
    }
    aliases = {alias for alias, _ in pairs}
    assert aliases <= set(freezer.all_urls())

    remaining = {url for pair in pairs for url in pair}
    for page in freezer.freeze_yield():
        remaining.discard(page.url)
        if not remaining:
            break
    assert not remaining

    for alias, target in pairs:
        redirect = destination / alias.strip("/") / "index.html"
        assert f'<link rel="canonical" href="{target}">' in redirect.read_text(encoding="utf-8")
        assert (destination / target.strip("/") / "index.html").is_file()
