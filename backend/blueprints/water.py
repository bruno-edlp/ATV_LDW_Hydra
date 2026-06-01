from flask import Blueprint, jsonify, request
from datetime import date
from models.schemas import WaterIntakeCreate, GoalUpdate
from models.storage import (
    add_intake,
    get_all_intakes,
    summary_for_date,
    get_goal,
    set_goal,
)
from pydantic import ValidationError

water_bp = Blueprint("water", __name__, url_prefix="/api/water")


@water_bp.get("/intakes")
def list_intakes():
    """
    Lista todos os registros de consumo de água.
    ---
    tags:
      - Água
    summary: Lista todos os registros de consumo
    description: Retorna todos os registros de ingestão de água cadastrados, do mais recente ao mais antigo.
    responses:
      200:
        description: Lista de registros de consumo
        schema:
          type: object
          properties:
            intakes:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                    example: 1
                  amount_ml:
                    type: integer
                    example: 300
                  date:
                    type: string
                    example: "2024-06-01"
                  note:
                    type: string
                    example: "Após o café"
            total_records:
              type: integer
              example: 5
    """
    intakes = get_all_intakes()
    return jsonify({"intakes": intakes, "total_records": len(intakes)}), 200


@water_bp.get("/summary")
def daily_summary():
    """
    Retorna o resumo diário de consumo de água.
    ---
    tags:
      - Água
    summary: Resumo do dia
    description: Retorna o total consumido, a meta, o percentual atingido e se a meta foi alcançada para uma data específica.
    parameters:
      - name: date
        in: query
        type: string
        required: false
        description: Data no formato YYYY-MM-DD (padrão é hoje)
        example: "2024-06-01"
    responses:
      200:
        description: Resumo de consumo do dia
        schema:
          type: object
          properties:
            date:
              type: string
              example: "2024-06-01"
            total_ml:
              type: integer
              example: 1200
            goal_ml:
              type: integer
              example: 2000
            remaining_ml:
              type: integer
              example: 800
            percentage:
              type: number
              example: 60.0
            goal_reached:
              type: boolean
              example: false
            intakes:
              type: array
              items:
                type: object
      400:
        description: Data inválida
    """
    date_str = request.args.get("date", str(date.today()))
    try:
        date.fromisoformat(date_str)
    except ValueError:
        return jsonify({"error": "Data inválida. Use o formato YYYY-MM-DD."}), 400

    summary = summary_for_date(date_str)
    return jsonify(summary), 200


@water_bp.post("/intake")
def register_intake():
    """
    Registra um novo consumo de água.
    ---
    tags:
      - Água
    summary: Registrar consumo de água
    description: Adiciona um novo registro de ingestão de água com validação via Pydantic.
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - amount_ml
          properties:
            amount_ml:
              type: integer
              description: Quantidade em ml (1 a 5000)
              example: 300
            date:
              type: string
              description: Data no formato YYYY-MM-DD (padrão é hoje)
              example: "2024-06-01"
            note:
              type: string
              description: Observação opcional (máx. 200 caracteres)
              example: "Após o almoço"
    responses:
      201:
        description: Registro criado com sucesso
      422:
        description: Dados inválidos
    """
    body = request.get_json(silent=True)
    if not body:
        return jsonify({"error": "Corpo da requisição ausente ou inválido."}), 400

    try:
        payload = WaterIntakeCreate(**body)
    except ValidationError as e:
        errors = [
            {"campo": err["loc"][-1], "mensagem": err["msg"]}
            for err in e.errors()
        ]
        return jsonify({"error": "Dados inválidos.", "detalhes": errors}), 422

    record = add_intake(payload.amount_ml, payload.date, payload.note)
    return jsonify({"message": "Consumo registrado com sucesso!", "intake": record}), 201


@water_bp.post("/goal")
def update_goal():
    """
    Atualiza a meta diária de consumo de água.
    ---
    tags:
      - Água
    summary: Atualizar meta diária
    description: Define uma nova meta de ingestão diária de água em ml.
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - goal_ml
          properties:
            goal_ml:
              type: integer
              description: Meta em ml (500 a 10000)
              example: 2500
    responses:
      200:
        description: Meta atualizada com sucesso
      422:
        description: Dados inválidos
    """
    body = request.get_json(silent=True)
    if not body:
        return jsonify({"error": "Corpo da requisição ausente ou inválido."}), 400

    try:
        payload = GoalUpdate(**body)
    except ValidationError as e:
        errors = [
            {"campo": err["loc"][-1], "mensagem": err["msg"]}
            for err in e.errors()
        ]
        return jsonify({"error": "Dados inválidos.", "detalhes": errors}), 422

    set_goal(payload.goal_ml)
    return jsonify({"message": "Meta atualizada com sucesso!", "goal_ml": payload.goal_ml}), 200
