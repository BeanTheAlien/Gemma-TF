# Gemma-TF
Can I teach an AI to play Team Fortress 2?

This relies on [Gemma 4 12B](https://huggingface.co/google/gemma-4-12B) and everything listed in dependencies.

# Dependencies
## uv
GTF requires uv for isolation security.
## transformers\[torch\]
GTF relies on Hugging Face transformers to run.
## mss
GTF uses mss to capture tf.exe.
## rcon
GTF requires rcon.source to be able to send commands to tf.exe.
### python-dotenv
With rcon, GTF requires a .env file with:
* HOST
* PORT
* PASS
## pydirectinput
GTF runs pydirectinput to actually broadcast key presses to tf.exe.