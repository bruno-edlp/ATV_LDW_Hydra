import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask
from flask_cors import CORS
from flasgger import Swagger
from blueprints import water_bp

SWAGGER_CONFIG = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs/",
}

SWAGGER_TEMPLATE = {
    "swagger": "2.0",
    "info": {
        "title": "Hydra API",
        "description": "API de controle de consumo diário de água 💧",
        "version": "1.0.0",
        "contact": {
            "name": "Hydra",
        },
    },
    "basePath": "/",
    "schemes": ["http"],
    "tags": [
        {
            "name": "Água",
            "description": "Endpoints para gerenciar consumo e metas de água",
        }
    ],
}


def create_app():
    app = Flask(__name__)
    CORS(app)

    Swagger(app, config=SWAGGER_CONFIG, template=SWAGGER_TEMPLATE)

    app.register_blueprint(water_bp)

    @app.get("/")
    def index():
        return {
            "app": "Hydra API",
            "version": "1.0.0",
            "docs": "/docs/",
            "endpoints": {
                "GET /api/water/intakes": "Lista todos os consumos",
                "GET /api/water/summary": "Resumo diário",
                "POST /api/water/intake": "Registrar consumo",
                "POST /api/water/goal": "Atualizar meta",
            },
        }

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=False, port=5000)