from pathlib import Path

import config


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        return _get_file_content_unchecked(working_directory, file_path)
    except Exception as ex:
        return f'Error: an exception occurred while executing function "get_file_content": "{ex}"'


def _get_file_content_unchecked(working_directory: str, file_path: str) -> str:
    working_directory_res = Path(working_directory).resolve()
    file_path_res = working_directory_res.joinpath(file_path).resolve()
    if working_directory_res not in file_path_res.parents:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if not file_path_res.is_file():
        return f'Error: File not found or is not a regular file: "{file_path}"'

    with open(file_path_res, "r") as f:
        content = f.read(config.MAX_FILE_LENGTH + 1)
        if len(content) > config.MAX_FILE_LENGTH:
            content = content[:-1]
            content += f'[...File "{file_path}" truncated at {config.MAX_FILE_LENGTH} characters]'
        
        return content
