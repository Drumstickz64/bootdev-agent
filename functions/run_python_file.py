from pathlib import Path
import subprocess


def run_python_file(working_directory: str, file_path: str, args: list[str] = []):
    try:
        return _run_python_file_unchecked(working_directory, file_path, args)
    except Exception as ex:
        return f"Error: executing Python file: {ex}"


def _run_python_file_unchecked(
    working_directory: str, file_path: str, args: list[str] = []
):
    working_directory_res = Path(working_directory).resolve()
    file_path_res = working_directory_res.joinpath(file_path).resolve()
    if working_directory_res not in file_path_res.parents:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not file_path_res.exists():
        return f'Error: File "{file_path}" not found.'

    if not file_path_res.is_file():
        return f'Error: "{file_path} is not a file'

    if not file_path_res.name.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    proc = subprocess.run(
        ["uv", "run", file_path_res, *args], capture_output=True, timeout=30.0
    )

    output_was_produced = len(proc.stdout) > 0 or len(proc.stderr) > 0
    message = (
        f'STDOUT: "{proc.stdout.decode()}"\n\nSTDERR: "{proc.stderr.decode()}"'
        if output_was_produced
        else "No output produced"
    )

    if proc.returncode != 0:
        message += f"\n\nProcess exited with code {proc.returncode}"

    return message
