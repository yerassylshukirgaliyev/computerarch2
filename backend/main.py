from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# Backend для финального проекта.
# Здесь сделана простая учебная модель SSD / FTL.
app = FastAPI(title="SSD / FTL Simulator", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SimulationRequest(BaseModel):
    blocks: int = Field(default=4, ge=2, le=20)
    pages_per_block: int = Field(default=6, ge=2, le=50)
    logical_pages: int = Field(default=10, ge=1, le=500)
    writes: int = Field(default=18, ge=1, le=500)


def page_name(index: int, pages_per_block: int) -> str:
    block = index // pages_per_block
    page = index % pages_per_block
    return f"Блок {block}, страница {page}"


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/simulate")
def simulate(request: SimulationRequest) -> dict:
    total_pages = request.blocks * request.pages_per_block

    if request.logical_pages >= total_pages:
        raise HTTPException(
            status_code=400,
            detail="Логических страниц должно быть меньше, чем физических страниц SSD.",
        )

    # Каждая физическая страница может быть free, valid или invalid.
    flash = [
        {"state": "free", "logical_page": None}
        for _ in range(total_pages)
    ]

    # FTL-таблица: какая логическая страница где лежит физически.
    mapping: dict[int, int] = {}
    log = []
    garbage_collections = 0
    physical_writes = 0

    for step in range(1, request.writes + 1):
        logical_page = (step - 1) % request.logical_pages

        old_physical_page = mapping.get(logical_page)
        if old_physical_page is not None:
            flash[old_physical_page]["state"] = "invalid"

        free_page = next(
            (index for index, page in enumerate(flash) if page["state"] == "free"),
            None,
        )

        # Упрощенная garbage collection:
        # когда свободных страниц нет, invalid-страницы снова становятся free.
        if free_page is None:
            garbage_collections += 1
            for page in flash:
                if page["state"] == "invalid":
                    page["state"] = "free"
                    page["logical_page"] = None

            free_page = next(
                (index for index, page in enumerate(flash) if page["state"] == "free"),
                None,
            )

        if free_page is None:
            raise HTTPException(
                status_code=409,
                detail="Не осталось свободных страниц. Уменьшите logical_pages или writes.",
            )

        flash[free_page]["state"] = "valid"
        flash[free_page]["logical_page"] = logical_page
        mapping[logical_page] = free_page
        physical_writes += 1

        log.append(
            {
                "step": step,
                "logical_page": logical_page,
                "physical_page": page_name(free_page, request.pages_per_block),
            }
        )

    free_pages = sum(1 for page in flash if page["state"] == "free")
    valid_pages = sum(1 for page in flash if page["state"] == "valid")
    invalid_pages = sum(1 for page in flash if page["state"] == "invalid")

    return {
        "stats": {
            "total_pages": total_pages,
            "logical_pages": request.logical_pages,
            "host_writes": request.writes,
            "physical_writes": physical_writes,
            "free_pages": free_pages,
            "valid_pages": valid_pages,
            "invalid_pages": invalid_pages,
            "garbage_collections": garbage_collections,
        },
        "mapping": [
            {
                "logical_page": logical_page,
                "physical_page": page_name(physical_page, request.pages_per_block),
            }
            for logical_page, physical_page in sorted(mapping.items())
        ],
        "pages": [
            {
                "number": index,
                "block": index // request.pages_per_block,
                "page": index % request.pages_per_block,
                "state": page["state"],
                "logical_page": page["logical_page"],
            }
            for index, page in enumerate(flash)
        ],
        "log": log[-12:],
    }
