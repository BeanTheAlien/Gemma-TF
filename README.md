# Gemma-TF
Can I teach an AI to play Team Fortress 2?

This relies on [Gemma 4 12B](https://huggingface.co/google/gemma-4-12B) and everything listed in dependencies.

You can change what model gets loaded (though the default is Gemma 4 12B) by changing the `MODEL_NAME` constant in `src\gemma_tf`.

# Dependencies
## uv
Isolation security.
## mss/pillow
Capture tf.exe.
## pydirectinput/pygetwindow
Broadcast key presses to tf.exe.
## ollama/pydantic
Serve an AI model and communicate with it with structured JSON.
## keyboard
Killswitch.