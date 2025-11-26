import subprocess
import time


def setup_ollama():
    model_name = "phi3.5:3.8b-mini-instruct-q4_K_M"
    print(f"--- Setting up Ollama Model: {model_name} ---")

    try:
        # 1. Check if Ollama is actually installed
        version = subprocess.run(["ollama", "--version"], capture_output=True, text=True)
        print(f"✔ Ollama found: {version.stdout.strip()}")

    except FileNotFoundError:
        print("\n[ERROR] Ollama is NOT installed.")
        print("Please download and install it from: https://ollama.com/download/windows")
        print("After installing, restart PyCharm and run this script again.")
        return

    # 2. Pull the model
    print("\nDownloading the model (approx 2.4 GB)... please wait.")
    print("This might take a few minutes depending on your internet.")

    try:
        # We use stream to show progress if possible, or just wait
        subprocess.run(["ollama", "pull", model_name], check=True)
        print("\n[SUCCESS] Model downloaded and ready!")

    except Exception as e:
        print(f"\n[ERROR] Failed to pull model: {e}")
        print("Make sure the Ollama app is running in the background (check your taskbar).")


if __name__ == "__main__":
    setup_ollama()