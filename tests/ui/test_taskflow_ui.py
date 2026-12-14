"""Pruebas E2E de TaskFlow IA usando Pytest y Playwright (Chromium).

Cada prueba dispone de un servidor Flask y una BD SQLite temporales.
"""

import pytest
from playwright.sync_api import expect


def _crear_desde_formulario(page, titulo, prioridad="Media", descripcion=""):
    """Completa el formulario y espera el POST y la recarga del listado."""
    page.locator("#titulo").fill(titulo)
    page.locator("#descripcion").fill(descripcion)
    page.locator("#prioridad").select_option(prioridad)
    with page.expect_response(
        lambda r: r.request.method == "POST" and r.url.endswith("/api/tasks")
    ) as respuesta:
        page.locator('#taskForm button[type="submit"]').click()
    assert respuesta.value.status == 201
    expect(page.locator("#taskTableBody tr").filter(has_text=titulo)).to_have_count(1)


def _crear_por_api(page, ui_server, titulo, prioridad="Media"):
    """Prepara datos sin depender de otras pruebas de interfaz."""
    respuesta = page.request.post(
        f"{ui_server}/api/tasks",
        data={"titulo": titulo, "prioridad": prioridad},
    )
    assert respuesta.status == 201
    return respuesta.json()["id"]


def test_ui_01_pagina_principal(taskflow_page):
    """UI-01: carga de interfaz, formulario y tabla."""
    page = taskflow_page
    expect(page).to_have_title("TaskFlow IA")
    expect(page.locator("#taskForm")).to_be_visible()
    expect(page.locator("#taskTableBody")).to_be_attached()
    expect(page.locator("#filterPrioridad")).to_be_visible()


def test_ui_02_crear_tarea(taskflow_page):
    """UI-02: registro desde formulario HTML."""
    _crear_desde_formulario(taskflow_page, "Crear desde navegador", "Alta", "Caso E2E")
    fila = taskflow_page.locator("#taskTableBody tr").filter(has_text="Crear desde navegador")
    expect(fila.locator(".priority-high")).to_have_text("Alta")


def test_ui_03_listar_tareas(taskflow_page, ui_server):
    """UI-03: el listado representa los registros de la API."""
    page = taskflow_page
    _crear_por_api(page, ui_server, "Listado A")
    _crear_por_api(page, ui_server, "Listado B")
    page.reload()
    expect(page.locator("#taskTableBody tr")).to_have_count(2)
    expect(page.locator("#taskTableBody")).to_contain_text("Listado A")
    expect(page.locator("#taskTableBody")).to_contain_text("Listado B")


def test_ui_04_editar_tarea(taskflow_page):
    """UI-04: edición mediante el botón Editar y el formulario existente."""
    page = taskflow_page
    _crear_desde_formulario(page, "Antes de editar")
    page.locator("#taskTableBody tr").filter(has_text="Antes de editar").get_by_role("button", name="Editar").click()
    expect(page.locator("#titulo")).to_have_value("Antes de editar")
    page.locator("#titulo").fill("Después de editar")
    with page.expect_response(
        lambda r: r.request.method == "PUT" and "/api/tasks/" in r.url
    ) as respuesta:
        page.locator('#taskForm button[type="submit"]').click()
    assert respuesta.value.status == 200
    expect(page.locator("#taskTableBody")).to_contain_text("Después de editar")
    expect(page.locator("#taskTableBody")).not_to_contain_text("Antes de editar")


def test_ui_05_eliminar_tarea(taskflow_page):
    """UI-05: confirma el diálogo nativo y elimina la fila."""
    page = taskflow_page
    _crear_desde_formulario(page, "Eliminar desde navegador")
    page.once("dialog", lambda dialog: dialog.accept())
    with page.expect_response(
        lambda r: r.request.method == "DELETE" and "/api/tasks/" in r.url
    ) as respuesta:
        page.locator("#taskTableBody tr").filter(has_text="Eliminar desde navegador").get_by_role("button", name="Eliminar").click()
    assert respuesta.value.status == 200
    expect(page.locator("#taskTableBody")).not_to_contain_text("Eliminar desde navegador")


def test_ui_06_filtrar_prioridad(taskflow_page, ui_server):
    """UI-06: filtro de prioridad desde la interfaz."""
    page = taskflow_page
    _crear_por_api(page, ui_server, "Solo Alta", "Alta")
    _crear_por_api(page, ui_server, "Solo Baja", "Baja")
    page.locator("#filterPrioridad").select_option("Alta")
    with page.expect_response(
        lambda r: r.request.method == "GET" and "prioridad=Alta" in r.url
    ):
        page.locator("#btnFiltrar").click()
    expect(page.locator("#taskTableBody")).to_contain_text("Solo Alta")
    expect(page.locator("#taskTableBody")).not_to_contain_text("Solo Baja")


def test_ui_07_filtrar_estado(taskflow_page, ui_server):
    """UI-07: estado se prepara mediante API porque la tabla no lo cambia."""
    page = taskflow_page
    completada = _crear_por_api(page, ui_server, "Terminada")
    _crear_por_api(page, ui_server, "Sin terminar")
    cambio = page.request.patch(
        f"{ui_server}/api/tasks/{completada}/estado",
        data={"estado": "Completada"},
    )
    assert cambio.status == 200
    page.locator("#filterEstado").select_option("Completada")
    with page.expect_response(
        lambda r: r.request.method == "GET" and "estado=Completada" in r.url
    ):
        page.locator("#btnFiltrar").click()
    expect(page.locator("#taskTableBody")).to_contain_text("Terminada")
    expect(page.locator("#taskTableBody")).not_to_contain_text("Sin terminar")


def test_ui_08_titulo_obligatorio(taskflow_page):
    """UI-08: la validación HTML5 impide el POST con título vacío."""
    page = taskflow_page
    page.locator("#titulo").fill("")
    page.locator('#taskForm button[type="submit"]').click()
    assert page.locator("#titulo").evaluate("el => el.validity.valueMissing")
    expect(page.locator("#taskTableBody tr")).to_have_count(0)


@pytest.mark.parametrize("ancho,alto", [(375, 812), (768, 1024)])
def test_ui_09_responsive(taskflow_page, ancho, alto):
    """UI-09: elementos principales accesibles en móvil y tableta.

    No afirma ausencia total de scroll horizontal en la tabla: el CSS
    existente debe evaluarse por separado para ese requisito.
    """
    page = taskflow_page
    page.set_viewport_size({"width": ancho, "height": alto})
    expect(page.locator("#taskForm")).to_be_visible()
    expect(page.locator("#filterPrioridad")).to_be_visible()
    expect(page.locator("#btnFiltrar")).to_be_visible()
