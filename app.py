from pathlib import Path
from datetime import datetime

from fastapi import (
    FastAPI,
    HTTPException
)

from fastapi.responses import FileResponse

from fastapi.staticfiles import (
    StaticFiles
)

from pydantic import (
    BaseModel,
    Field,
    field_validator
)

from core.query_classifier import (
    QueryClassifier
)

from core.cost_optimizer import (
    CostOptimizer
)

from core.router import (
    SemanticRouter
)

from services.service_profiles import (
    ServiceRegistry
)

from database import Database


# ============================================================
# PATHS
# ============================================================

BASE_DIR = (
    Path(__file__).resolve().parent
)

STATIC_DIR = (
        BASE_DIR / "static"
)


# ============================================================
# FASTAPI
# ============================================================

app = FastAPI(

    title="Semantic Cost Optimizer",

    description=(
        "Semantic query routing and "
        "cost-latency optimization system."
    ),

    version="1.0.0"

)


# ============================================================
# STATIC FILES
# ============================================================

app.mount(

    "/static",

    StaticFiles(
        directory=STATIC_DIR
    ),

    name="static"

)


# ============================================================
# CORE COMPONENTS
# ============================================================

print()
print("=" * 60)
print("SEMANTIC COST OPTIMIZER")
print("=" * 60)

classifier = QueryClassifier()

service_registry = (
    ServiceRegistry()
)

optimizer = CostOptimizer(
    registry=service_registry
)

router = SemanticRouter(
    classifier,
    optimizer
)

database = Database()

print("=" * 60)
print("BACKEND READY")
print("=" * 60)
print()


# ============================================================
# REQUEST MODEL
# ============================================================

class QueryRequest(BaseModel):

    query: str = Field(
        min_length=2,
        max_length=500
    )

    cost_weight: float = Field(
        default=0.7,
        ge=0,
        le=1
    )

    latency_weight: float = Field(
        default=0.3,
        ge=0,
        le=1
    )

    @field_validator("query")
    @classmethod
    def validate_query(
            cls,
            value
    ):

        value = value.strip()

        if len(value) < 2:

            raise ValueError(
                "Query must contain at least "
                "2 characters."
            )

        return value


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():

    return FileResponse(
        STATIC_DIR / "index.html"
    )


# ============================================================
# OPTIMIZE
# ============================================================

@app.post("/optimize")
def optimize_query(
        request: QueryRequest
):

    total_weight = (
            request.cost_weight +
            request.latency_weight
    )

    if total_weight <= 0:

        raise HTTPException(

            status_code=400,

            detail=(
                "Cost and latency weights "
                "cannot both be zero."
            )

        )

    cost_weight = (
            request.cost_weight /
            total_weight
    )

    latency_weight = (
            request.latency_weight /
            total_weight
    )

    try:

        result = router.route(

            request.query,

            cost_weight=
            cost_weight,

            latency_weight=
            latency_weight

        )

        if (
                result["status"]
                == "optimized"
        ):

            database.save_query(

                request.query,

                result[
                    "classification"
                ],

                result[
                    "optimization"
                ]

            )

        return result

    except Exception as error:

        print(
            "Optimization error:",
            error
        )

        raise HTTPException(

            status_code=500,

            detail=str(error)

        )


# ============================================================
# SERVICES
# ============================================================

@app.get("/services")
def get_services():

    return [

        service.to_dict()

        for service
        in service_registry.get_all_services()

    ]


# ============================================================
# HISTORY
# ============================================================

@app.get("/history")
def get_history(
        limit: int = 20
):

    limit = max(
        1,
        min(
            limit,
            100
        )
    )

    return database.get_history(
        limit
    )


# ============================================================
# STATISTICS
# ============================================================

@app.get("/stats")
def get_statistics():

    return database.get_statistics()


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health_check():

    api_status = "ok"

    database_status = "ok"

    semantic_status = "ok"

    try:

        connection = (
            database.connect()
        )

        connection.execute(
            "SELECT 1"
        )

        connection.close()

    except Exception:

        database_status = "error"

    try:

        if (
                classifier.engine.model
                is None
        ):

            semantic_status = "error"

    except Exception:

        semantic_status = "error"

    service_count = len(
        service_registry
        .get_all_services()
    )

    healthy = (

            database_status == "ok"

            and

            semantic_status == "ok"

            and

            service_count > 0

    )

    return {

        "status":
            "healthy"
            if healthy
            else "degraded",

        "api":
            api_status,

        "database":
            database_status,

        "semantic_engine":
            semantic_status,

        "services":
            service_count,

        "timestamp":
            datetime.now().isoformat()

    }


# ============================================================
# RUN INFORMATION
# ============================================================

@app.get("/api/info")
def api_info():

    return {

        "name":
            "Semantic Cost Optimizer",

        "version":
            "1.0.0",

        "status":
            "running",

        "endpoints": [

            "/",

            "/optimize",

            "/services",

            "/history",

            "/stats",

            "/health"

        ]

    }