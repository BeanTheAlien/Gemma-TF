import os
from dotenv import load_dotenv
from mss import MSS
from transformers import AutoProcessor, AutoModelForMultimodalLM
from rcon.source import Client
load_dotenv()
def shot():
    with MSS() as m: return m.shot()
def cmd(cmd: str, *arg: str):
    with Client(os.environ["HOST"], os.environ["PORT"], os.environ["PASS"]) as cli: return cli.run(cmd, *arg)

processor = AutoProcessor.from_pretrained("google/gemma-4-12B")
model = AutoModelForMultimodalLM.from_pretrained("google/gemma-4-12B", device_map="auto")

binds = {
    #
}

def main() -> None:
    print("Hello from gemma-tf!")
