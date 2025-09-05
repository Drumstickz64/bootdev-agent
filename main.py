import argparse
import os
import sys
from dataclasses import dataclass

from dotenv import load_dotenv
from google import genai
from google.genai import types

import config
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import schema_write_file, write_file

WORKING_DIRECTORY = "calculator/"

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]
)

functions = {
    get_file_content.__name__: get_file_content,
    get_files_info.__name__: get_files_info,
    run_python_file.__name__: run_python_file,
    write_file.__name__: write_file,
}


@dataclass
class Args:
    prompt: str
    verbose: bool


@dataclass
class Env:
    api_key: str


class Printer:
    def __init__(self, verbose=False) -> None:
        self._is_verbose = verbose

    def message(self, msg: str) -> None:
        print(msg)

    def error(self, msg: str) -> None:
        print(msg, file=sys.stderr)

    def verbose(self, msg: str) -> None:
        if self._is_verbose:
            print(msg)

    # TODO: come up with a better name
    def forking(self, normal_msg: str, verbose_msg: str) -> None:
        if self._is_verbose:
            print(verbose_msg)
        else:
            print(normal_msg)


def main() -> None:
    try:
        args = parse_args()
        env = load_env()

        printer = Printer(args.verbose)

        configuration = types.GenerateContentConfig(
            system_instruction=config.SYSTEM_PROMPT,
            tools=[available_functions],
        )

        client = genai.Client(api_key=env.api_key)

        messages = [
            types.Content(role="user", parts=[types.Part.from_text(text=args.prompt)])
        ]

        for _ in range(20):
            response = client.models.generate_content(
                model="gemini-2.0-flash-001", contents=messages, config=configuration
            )

            printer.verbose(f"Usage prompt: {args.prompt}\n")

            for candidate in response.candidates:
                messages.append(candidate.content)

            if response.function_calls is not None:
                function_responses: list[types.Part] = []
                for function_call in response.function_calls:
                    try:
                        function_call_result = call_function(function_call, printer)
                        printer.verbose(
                            f"-> {function_call_result.parts[0].function_response.response}"
                        )
                        function_responses.append(
                            types.Part.from_function_response(
                                name=function_call.name,
                                response=function_call_result.parts[
                                    0
                                ].function_response.response,
                            )
                        )

                    except (AttributeError, IndexError, KeyError, TypeError) as ex:
                        raise Exception(
                            f"FATAL: Function call response was malformed: {ex}"
                        )

                messages.append(
                    types.Content(
                        role="user",
                        parts=function_responses,
                    )
                )

            elif response.text is not None:
                printer.message(response.text)
                break

            else:
                printer.error("No useful response was returned from the model.")

            if response.usage_metadata is not None:
                printer.verbose(
                    f"Prompt tokens: {response.usage_metadata.prompt_token_count or 'Not available'}"
                )
                printer.verbose(
                    f"Response tokens: {response.usage_metadata.candidates_token_count or 'Not available'}"
                )
            else:
                printer.verbose("Usage metadata not available")

    except CliException as ex:
        print(f"error: {ex}", file=sys.stderr)


def call_function(function_call: types.FunctionCall, printer: Printer) -> types.Content:
    printer.forking(
        f" - Calling function: {function_call.name}",
        f"Calling function: {function_call.name}({function_call.args})",
    )

    assert function_call.name is not None

    if function_call.name not in functions:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call.name,
                    response={"error": f"unknown function {function_call.name}"},
                )
            ],
        )

    fn = functions[function_call.name]
    kwargs = function_call.args or dict()
    result = fn(WORKING_DIRECTORY, **kwargs)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call.name, response={"result": result}
            )
        ],
    )


def parse_args() -> Args:
    arg_parser = argparse.ArgumentParser(prog="cli-agent")
    arg_parser.add_argument(
        "prompt", help="The prompt that will be passed to the model"
    )
    arg_parser.add_argument(
        "-V", "--verbose", help="Use verbose output", action="store_true"
    )

    args = arg_parser.parse_args()

    return Args(prompt=args.prompt, verbose=args.verbose)


def load_env() -> Env:
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise Exception("GEMINI_API_KEY environment variable not set")

    return Env(api_key=api_key)


class CliException(Exception):
    pass


if __name__ == "__main__":
    main()
