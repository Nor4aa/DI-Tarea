from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

INCIDENCIAS = [
    {"id": 1, "titulo": "Corte de red", "categoria": "red", "gravedad": 4, "resuelta": True},
    {"id": 2, "titulo": "Router averiado", "categoria": "hardware", "gravedad": 5, "resuelta": False},
    {"id": 3, "titulo": "Error en aplicación", "categoria": "software", "gravedad": 3, "resuelta": True},
    {"id": 4, "titulo": "Servidor caído", "categoria": "hardware", "gravedad": 5, "resuelta": False},
    {"id": 5, "titulo": "Lentitud en red", "categoria": "red", "gravedad": 2, "resuelta": True},
]


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        "base.html",
        {
            "request": request,
            "contenido": "<p>Ve a <a href='/informe'>/informe</a> para ver el informe.</p>",
        },
    )


@app.get("/informe", response_class=HTMLResponse)
async def informe(
    request: Request,
    categoria: Optional[str] = Query(None),
    min_gravedad: int = Query(0, ge=0, le=5),
):
    # Filtrado
    incidencias_filtradas = []
    for i in INCIDENCIAS:
        if categoria and i["categoria"] != categoria:
            continue
        if i["gravedad"] < min_gravedad:
            continue
        incidencias_filtradas.append(i)

    # Resumen
    total = len(incidencias_filtradas)
    resueltas = sum(1 for i in incidencias_filtradas if i["resuelta"])
    porcentaje = round((resueltas / total * 100), 2) if total > 0 else 0

    resumen = {
        "total": total,
        "resueltas": resueltas,
        "porcentaje": porcentaje,
    }

    # Gráfico
    categorias_posibles = ["red", "hardware", "software"]
    labels = categorias_posibles
    values = [
        sum(1 for i in incidencias_filtradas if i["categoria"] == c)
        for c in categorias_posibles
    ]

    return templates.TemplateResponse(
        "informe.html",
        {
            "request": request,
            "incidencias": incidencias_filtradas,
            "resumen": resumen,
            "labels": labels,
            "values": values,
            "categoria": categoria,
            "min_gravedad": min_gravedad,
        },
    )


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
