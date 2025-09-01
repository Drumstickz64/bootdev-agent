from functions.get_files_info import _get_files_info_unchecked
from functions.get_file_content import _get_file_content_unchecked
from functions.write_file import _write_file_unchecked

WORKING_DIRECTORY = "calculator"

def main():
    print('Testing "get_files_info"')
    test_get_files_info([".", "pkg", "/bin", "../"])
    print('Testing "get_file_content"')
    test_get_file_content(["main.py", "pkg/calculator.py", "lorem.txt", "non-extent.py", "pkg", "/bin/cat", ".", "../"])
    print('Testing "write_file"')
    test_write_file([
        ("write.txt", "This text was automatically written"),
        ("pkg/nested_write.txt", "This text was written automatically into a nested path"),
        ("pkg/created/created.txt", "This file and its directory were created automatically"),
        ("/root/invalid", "outside working_directory"),
        ("../", "outside working_directory"),
    ])


def test_get_files_info(test_paths: list[str]) -> None:
    
    for path in test_paths:
        path_display = "current" if path == "." else path
        print(f'Result for "{path_display}" directory:')

        result = _get_files_info_unchecked(WORKING_DIRECTORY, path)
        print(result)

        print()


def test_get_file_content(file_names: list[str]) -> None:
    for file_name in file_names:
        print(f"Result for {file_name} directory:")

        result = _get_file_content_unchecked(WORKING_DIRECTORY, file_name)
        print(result)

        print()


def test_write_file(args: list[tuple[str, str]]) -> None:
    for (file_path, content) in args:
        result = _write_file_unchecked(WORKING_DIRECTORY, file_path, content)
        print(result)


if __name__ == '__main__':
    main()