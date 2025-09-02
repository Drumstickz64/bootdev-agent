import argparse
from dataclasses import dataclass
import os
import sys
from google import genai
from google.genai import types
from dotenv import load_dotenv


@dataclass
class Args:
    prompt: str
    verbose: bool


@dataclass
class Env:
    api_key: str


def main() -> None:
    try:
        args = parse_args()
        env = load_env()

        printer = Printer(args.verbose)

        client = genai.Client(api_key=env.api_key)
        messages = types.Content(role="user", parts=[types.Part(text=args.prompt)])
        response = client.models.generate_content(
            model="gemini-2.0-flash-001", contents=messages
        )

        printer.verbose(f"Usage prompt: {args.prompt}\n")

        if response.text is not None:
            printer.message(response.text)
        else:
            printer.error("Response did not have a text message")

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


class Printer:
    def __init__(self, verbose=False) -> None:
        self._is_verbose = verbose

    def message(self, msg: str):
        print(msg)

    def error(self, msg: str):
        print(msg, file=sys.stderr)

    def verbose(self, msg: str):
        if self._is_verbose:
            self.message(msg)


class CliException(Exception):
    pass


if __name__ == "__main__":
    main()
