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

# Launch
Requires serving the AI over Ollama:
```bat
ollama serve
```

With the model pulled:
```bat
ollama pull gemma4:12b
```

With TF2 running with extra args:
```bat
-insecure -windowed -noborder -w 1280 -h 720
```

With this set in TF2:
```
m_rawinput 0
```