"""The Anthropic API behind the `ask(request)` function that the evaluation layer expects."""
import anthropic

from ..evaluation.match import ModelUnavailable


def connect():
    """Uses the key in ANTHROPIC_API_KEY."""
    client = anthropic.Anthropic()

    def ask(request):
        try:
            return client.messages.create(**request).to_dict()
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError, anthropic.BadRequestError):
            raise                                       # trying again won't help, so this stops the run
        except (anthropic.APIStatusError, anthropic.APIConnectionError) as error:
            raise ModelUnavailable(str(error)) from error

    return ask
