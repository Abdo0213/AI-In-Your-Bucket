import time
import uuid
import uvicorn
import os
from fastapi import FastAPI
from pydantic import BaseModel
from vllm import AsyncLLMEngine, AsyncEngineArgs, SamplingParams
from transformers import AutoTokenizer

app = FastAPI()

engine = None
tokenizer = None

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: list[Message]
    max_tokens: int = 150
    temperature: float = 0.7

class ChatResponse(BaseModel):
    text: str
    metrics: dict

@app.on_event("startup")
async def startup_event():
    global engine, tokenizer
    
    # We look for the model in the "model" subdirectory, or you can specify the actual folder name
    model_path = "./model" 
    
    if not os.path.exists(model_path):
        print(f"WARNING: Model path '{model_path}' does not exist. Ensure the model is placed there before running inference.")
    else:
        # Initialize the vLLM engine
        engine_args = AsyncEngineArgs(model=model_path, trust_remote_code=True)
        engine = AsyncLLMEngine.from_engine_args(engine_args)
        
        # Initialize the tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_path)

@app.post("/generate", response_model=ChatResponse)
async def generate(request: ChatRequest):
    if engine is None or tokenizer is None:
        return ChatResponse(
            text="Error: Model engine is not initialized. Please check if the model is located in the './model' directory.",
            metrics={}
        )
    
    request_id = str(uuid.uuid4())
    
    # Format the messages using the model's chat template
    messages_dict = [{"role": m.role, "content": m.content} for m in request.messages]
    
    try:
        prompt_text = tokenizer.apply_chat_template(
            messages_dict, 
            tokenize=False, 
            add_generation_prompt=True
        )
    except Exception as e:
        print(f"Chat template error, falling back to basic formatting: {e}")
        prompt_text = "\n".join([f"{m.role}: {m.content}" for m in request.messages]) + "\nassistant: "
    
    sampling_params = SamplingParams(max_tokens=request.max_tokens, temperature=request.temperature)
    results_generator = engine.generate(prompt_text, sampling_params, request_id)
    
    final_output = None
    async for request_output in results_generator:
        final_output = request_output
        
    metrics = final_output.metrics
    if metrics:
        ttft = metrics.first_token_ts - metrics.scheduled_ts if metrics.first_token_ts and metrics.scheduled_ts else 0
        latency = metrics.last_token_ts - metrics.queued_ts if metrics.last_token_ts and metrics.queued_ts else 0
        decode = metrics.last_token_ts - metrics.first_token_ts if metrics.last_token_ts and metrics.first_token_ts else 0
        inference = ttft + decode
        
        num_tokens = len(final_output.outputs[0].token_ids)
        throughput = num_tokens / latency if latency > 0 else 0
        
        metrics_dict = {
            "ttft": ttft,
            "latency": latency,
            "decode": decode,
            "inference": inference,
            "throughput": throughput,
            "num_tokens": num_tokens
        }
    else:
        metrics_dict = {}
        
    return ChatResponse(
        text=final_output.outputs[0].text,
        metrics=metrics_dict
    )

if __name__ == "__main__":
    uvicorn.run("backend:app", host="0.0.0.0", port=8000, reload=True)
