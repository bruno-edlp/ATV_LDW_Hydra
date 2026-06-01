# 💧 Hydra — Controle de Consumo de Água

Aplicação completa para monitorar a ingestão diária de água, com backend Flask, frontend Flet e landing page estática.

---

## 📁 Estrutura

```
hydra/
├── backend/
│   ├── app.py              # Flask app factory + Swagger (Flasgger)
│   ├── blueprints/
│   │   └── water.py        # Blueprint com 4 endpoints REST
│   ├── models/
│   │   ├── schemas.py      # Pydantic v2 models
│   │   └── storage.py      # Armazenamento em memória
│   └── requirements.txt
├── frontend/
│   ├── main.py             # App desktop com Flet
│   └── requirements.txt
└── landing/
    └── index.html          # Landing page estática (Tailwind CSS)
```

---

## 🔧 Backend (Flask)

### Instalação
```bash
cd backend
pip install -r requirements.txt
python app.py
```

API disponível em `http://localhost:5000`  
Swagger UI em `http://localhost:5000/docs/`

### Endpoints

| Método | Rota                   | Descrição                          |
|--------|------------------------|------------------------------------|
| GET    | `/api/water/intakes`   | Lista todos os registros           |
| GET    | `/api/water/summary`   | Resumo diário (meta, % atingida)   |
| POST   | `/api/water/intake`    | Registra consumo (validado Pydantic)|
| POST   | `/api/water/goal`      | Atualiza meta diária               |

---

## 🖥️ Frontend (Flet)

### Instalação
```bash
cd frontend
pip install -r requirements.txt
python main.py
```

> O backend precisa estar rodando antes de iniciar o frontend.

---

## 🌐 Landing Page

Abra `landing/index.html` diretamente no navegador. Não requer servidor.

---

## 📦 Tecnologias

- **Flask 3** + **Flasgger** (Swagger) + **Flask-CORS**
- **Pydantic v2** para validação de dados
- **Flet** para o frontend desktop em Python
- **Tailwind CSS** para a landing page
