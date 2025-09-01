import os
from pathlib import Path


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        return _write_file_unchecked(working_directory, file_path, content)
    except Exception as ex:
        return f'Error: an exception occurred while executing function "write_file": "{ex}"'


def _write_file_unchecked(working_directory: str, file_path: str, content: str) -> str:
    working_directory_res = Path(working_directory).resolve()
    file_path_res = working_directory_res.joinpath(file_path).resolve()
    if working_directory_res not in file_path_res.parents:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    os.makedirs(file_path_res.parent, exist_ok=True)

    with open(file_path_res, "w") as f:
        f.write(content)
    
    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
