import os
from pathlib import Path

from google.genai import types


def get_files_info(working_directory: str, directory=".") -> str:
    try:
        return _get_files_info_unchecked(working_directory, directory)
    except Exception as ex:
        return f'Error: an exception occurred while executing function "get_files_info": "{ex}"'


schema_get_files_info = types.FunctionDeclaration(
    name=get_files_info.__name__,
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


def _get_files_info_unchecked(working_directory: str, directory=".") -> str:
    working_directory_res = Path(working_directory).resolve()
    directory_res = working_directory_res.joinpath(directory).resolve()

    if (
        directory_res != working_directory_res
        and working_directory_res not in directory_res.parents
    ):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not directory_res.is_dir():
        return f'Error: "{directory}" is not a directory'

    entries = os.listdir(directory_res)

    entries_res: list[Path] = []
    for entry in entries:
        entry_res = directory_res.joinpath(entry).resolve()
        if working_directory_res not in entry_res.parents:
            return f'Error: Entry "{entry}" resolves outside of the permitted working directory'

        entries_res.append(entry_res)

    return "\n".join(map(_create_file_info_str, entries_res))


def _create_file_info_str(entry: Path) -> str:
    name = entry.name
    size = os.path.getsize(entry)
    is_dir = entry.is_dir()

    return f"- {name}: file_size={size} bytes, is_dir={is_dir}"
