import os
from pathlib import Path

from google.genai import types


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        return _write_file_unchecked(working_directory, file_path, content)
    except Exception as ex:
        return f'Error: an exception occurred while executing function "write_file": "{ex}"'


schema_write_file = types.FunctionDeclaration(
    name=write_file.__name__,
    description="Writes content to a file, creating directories if needed, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to write to, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write to the file.",
            ),
        },
        required=["file_path", "content"],
    ),
)


def _write_file_unchecked(working_directory: str, file_path: str, content: str) -> str:
    working_directory_res = Path(working_directory).resolve()
    file_path_res = working_directory_res.joinpath(file_path).resolve()
    if working_directory_res not in file_path_res.parents:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    os.makedirs(file_path_res.parent, exist_ok=True)

    with open(file_path_res, "w") as f:
        f.write(content)

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
