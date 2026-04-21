export OLLAMA_KEEP_ALIVE=30m      # keep model loaded 30min (vs 5min default)
export OLLAMA_FLASH_ATTENTION=true # force flash attention on
export OLLAMA_BATCH_SIZE=64
export OLLAMA_NUM_THREADS=4
export OLLAMA_CONTEXT_LENGTH=4096
ollama serve