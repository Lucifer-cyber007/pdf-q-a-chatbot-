
try:
    import tokenizers
    print(f"SUCCESS: tokenizers version {tokenizers.__version__}")
except ImportError as e:
    print(f"FAILURE: {e}")
except Exception as e:
    print(f"FAILURE: {e}")
