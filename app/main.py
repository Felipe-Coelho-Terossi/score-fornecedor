from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers import ranking, score_wehandle, ranking_geral, fornecedor, chatbot, contratante

app = FastAPI(title="Score do Fornecedor")
app.mount("/app", StaticFiles(directory="static", html=True), name="static")
app.include_router(ranking.router)
app.include_router(score_wehandle.router)
app.include_router(ranking_geral.router)
app.include_router(fornecedor.router)
app.include_router(chatbot.router)
app.include_router(contratante.router)


@app.get("/")
def health():
    return {"status": "ok"}
