from flask_frozen import Freezer

from extension_explorer.util import get_extension_explorer_data_filename, get_extensions, get_latest_patch_versions
from extension_explorer.views import LANGS, app

freezer = Freezer(app)


@freezer.register_generator
def extensions_json():
    yield {}


@freezer.register_generator
def extension():
    for lang in LANGS:
        for identifier in get_extensions():
            yield {"lang": lang, "identifier": identifier}


@freezer.register_generator
def extension_documentation():
    for lang in LANGS:
        for identifier, extension in get_extensions().items():
            if "master" not in extension["versions"]:
                yield {"lang": lang, "identifier": identifier, "version": "master"}


@freezer.register_generator
def extension_release_series():
    extensions = get_extensions(get_extension_explorer_data_filename())
    for lang in LANGS:
        for identifier, extension in extensions.items():
            for minor in get_latest_patch_versions(extension):
                yield {"lang": lang, "identifier": identifier, "minor": minor}


@freezer.register_generator
def extension_metadata_file():
    for lang in LANGS:
        for identifier, extension in get_extensions().items():
            for version in extension["versions"]:
                yield {"lang": lang, "identifier": identifier, "version": version}


@freezer.register_generator
def extension_documentation_file():
    for lang in LANGS:
        for identifier, extension in get_extensions().items():
            for version in extension["versions"]:
                yield {"lang": lang, "identifier": identifier, "version": version}


if __name__ == "__main__":
    freezer.freeze()
