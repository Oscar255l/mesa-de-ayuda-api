"""Pruebas de tickets: flujo completo, permisos por rol e historial."""

import pytest

TICKET = {"titulo": "No enciende el PC", "descripcion": "Desde esta mañana", "categoria": "hardware"}


@pytest.fixture
def ticket_de_ana(client, login):
    respuesta = client.post("/tickets", json=TICKET, headers=login("ana"))
    assert respuesta.status_code == 201
    return respuesta.json()["id"]


def test_solicitante_abre_ticket(client, login):
    respuesta = client.post("/tickets", json=TICKET, headers=login("ana"))
    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["estado"] == "abierto"
    assert datos["prioridad"] == "media"
    assert datos["solicitante"]["nombre"] == "Ana"
    assert datos["tecnico"] is None


def test_titulo_muy_corto_responde_422(client, login):
    respuesta = client.post("/tickets", json={**TICKET, "titulo": "PC"}, headers=login("ana"))
    assert respuesta.status_code == 422


def test_tecnico_no_abre_tickets(client, login):
    assert client.post("/tickets", json=TICKET, headers=login("tomas")).status_code == 403


def test_solicitante_solo_ve_sus_tickets(client, login, ticket_de_ana):
    client.post("/tickets", json=TICKET, headers=login("bea"))

    lista_ana = client.get("/tickets", headers=login("ana")).json()
    assert [t["id"] for t in lista_ana] == [ticket_de_ana]

    assert client.get(f"/tickets/{ticket_de_ana}", headers=login("bea")).status_code == 403
    assert len(client.get("/tickets", headers=login("tomas")).json()) == 2


def test_filtro_por_estado(client, login, ticket_de_ana):
    cabecera = login("tomas")
    assert len(client.get("/tickets?estado=abierto", headers=cabecera).json()) == 1
    assert client.get("/tickets?estado=cerrado", headers=cabecera).json() == []


def test_tecnico_toma_ticket_y_queda_en_historial(client, login, usuarios, ticket_de_ana):
    cambios = {"estado": "en_progreso", "tecnico_id": usuarios["tomas"].id}
    respuesta = client.patch(f"/tickets/{ticket_de_ana}", json=cambios, headers=login("tomas"))
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "en_progreso"
    assert respuesta.json()["tecnico"]["nombre"] == "Tomás"

    historial = client.get(f"/tickets/{ticket_de_ana}/historial", headers=login("ana")).json()
    assert [h["accion"] for h in historial] == ["creado", "cambio_estado", "asignacion"]
    assert historial[1]["valor_anterior"] == "abierto"
    assert historial[1]["valor_nuevo"] == "en_progreso"


def test_solicitante_no_cambia_estado(client, login, ticket_de_ana):
    respuesta = client.patch(f"/tickets/{ticket_de_ana}", json={"estado": "cerrado"}, headers=login("ana"))
    assert respuesta.status_code == 403


def test_tecnico_no_puede_asignar_a_otro(client, login, usuarios, ticket_de_ana):
    cambios = {"tecnico_id": usuarios["luis"].id}
    assert client.patch(f"/tickets/{ticket_de_ana}", json=cambios, headers=login("tomas")).status_code == 403


def test_tecnico_no_toca_ticket_de_otro_tecnico(client, login, usuarios, ticket_de_ana):
    client.patch(f"/tickets/{ticket_de_ana}", json={"tecnico_id": usuarios["luis"].id}, headers=login("admin"))
    respuesta = client.patch(f"/tickets/{ticket_de_ana}", json={"estado": "resuelto"}, headers=login("tomas"))
    assert respuesta.status_code == 403


def test_ticket_cerrado_no_se_modifica(client, login, ticket_de_ana):
    cerrado = client.patch(f"/tickets/{ticket_de_ana}", json={"estado": "cerrado"}, headers=login("admin"))
    assert cerrado.status_code == 200
    assert cerrado.json()["cerrado_en"] is not None

    otra_vez = client.patch(f"/tickets/{ticket_de_ana}", json={"estado": "abierto"}, headers=login("admin"))
    assert otra_vez.status_code == 409


def test_comentarios(client, login, ticket_de_ana):
    ruta = f"/tickets/{ticket_de_ana}/comentarios"
    assert client.post(ruta, json={"texto": "¿Alguna novedad?"}, headers=login("ana")).status_code == 201
    assert client.post(ruta, json={"texto": "Voy en camino"}, headers=login("tomas")).status_code == 201
    assert client.post(ruta, json={"texto": "Hola"}, headers=login("bea")).status_code == 403

    detalle = client.get(f"/tickets/{ticket_de_ana}", headers=login("ana")).json()
    assert [c["texto"] for c in detalle["comentarios"]] == ["¿Alguna novedad?", "Voy en camino"]


def test_ticket_inexistente_responde_404(client, login):
    assert client.get("/tickets/9999", headers=login("admin")).status_code == 404


def test_reporte_resumen_solo_admin(client, login, ticket_de_ana):
    client.patch(f"/tickets/{ticket_de_ana}", json={"estado": "cerrado"}, headers=login("admin"))

    respuesta = client.get("/reportes/resumen", headers=login("admin"))
    assert respuesta.status_code == 200
    reporte = respuesta.json()
    assert reporte["total"] == 1
    assert reporte["por_estado"]["cerrado"] == 1
    assert reporte["por_estado"]["abierto"] == 0
    assert reporte["horas_promedio_cierre"] is not None

    assert client.get("/reportes/resumen", headers=login("tomas")).status_code == 403
