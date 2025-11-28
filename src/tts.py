"""Text-to-speech module using macOS 'say' command."""

import subprocess


def say(text, voice=None, rate=None):
    """
    Wrap the macOS 'say' CLI to speak text.

    :param text: String of text to be spoken.
    :param voice: Name of a voice installed on the system (e.g. 'Alex', 'Samantha').
    :param rate: Words per minute (integer). Default is ~200 if not specified.
    """
    cmd = ["say"]

    # Set the voice if provided
    if voice:
        cmd += ["-v", voice]

    # Set rate if provided
    if rate:
        cmd += ["-r", str(rate)]

    # Finally, add the text
    cmd += [text]

    # Execute the 'say' command
    subprocess.run(cmd)
