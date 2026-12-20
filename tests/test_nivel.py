import base64
import json
import re

import pytest

from mgitems.nucleo import Nucleo

# La experiencia de algunos niveles, como la pide el juego (`ProfileStats.data.levels`).
EXPERIENCIA = {1: 0, 2: 300, 10: 1900, 50: 18000, 99: 130000}


@pytest.fixture
def nucleo():
    return Nucleo()


def experiencia_que_deja(script: str) -> dict:
    """La experiencia de cada habilidad después de correr el Script, como la suma el juego."""
    habilidades = {nombre: int(valor) for nombre, valor in re.findall(r"user\.attr level/(\w+) (\d+)", script)}
    for nombre, valor in re.findall(r"levelup\.(\w+) (\d+)", script):
        habilidades[nombre] += min(max(int(valor), 10), 100)  # el juego da de 10 a 100 por vez
    return habilidades


@pytest.mark.parametrize("nivel", EXPERIENCIA)
def test_el_encode_deja_justo_la_experiencia_del_nivel(nucleo, nivel):
    resultado = nucleo.dar_nivel(nivel)

    script = base64.b64decode(resultado["encode"]).decode("utf-8")
    habilidades = experiencia_que_deja(script)
    assert resultado["nivel"] == nivel
    assert set(habilidades) == {"social", "competitive", "explorer"}
    # El nivel 1 queda con 10 (lo del `levelup`): el 2 pide 300.
    assert sum(habilidades.values()) == max(EXPERIENCIA[nivel], 10)


def test_la_experiencia_se_reparte_entre_las_tres_habilidades(nucleo):
    script = nucleo.dar_nivel(99)["script"]

    valores = experiencia_que_deja(script).values()
    assert max(valores) - min(valores) <= 10


def test_termina_con_levelup_para_que_el_juego_muestre_el_nuevo_nivel(nucleo):
    lineas = [linea.strip() for linea in nucleo.dar_nivel(30)["script"].splitlines() if linea.strip()]

    assert lineas[-2] == "levelup.explorer 10"


@pytest.mark.parametrize("nivel", [0, 100, -5, "50", 2.5, True, None])
def test_rechaza_lo_que_no_es_un_nivel_del_juego(nucleo, nivel):
    resultado = nucleo.dar_nivel(nivel)

    assert resultado["ok"] is False
    assert "del 1 al 99" in resultado["error"]


def atributos_del_objeto(script: str) -> tuple[str, dict]:
    """El Item y los atributos con que llega (`inventory.addOptions <Item> <n> null <JSON>`)."""
    linea = next(linea.split() for linea in script.splitlines() if "inventory.addOptions" in linea)
    return linea[1], json.loads(linea[4])


@pytest.mark.parametrize("nivel", EXPERIENCIA)
def test_el_objeto_de_mochila_deja_la_experiencia_del_nivel_al_usarlo(nucleo, nivel):
    resultado = nucleo.objeto_de_nivel(nivel)

    ruta, atributos = atributos_del_objeto(base64.b64decode(resultado["encode"]).decode("utf-8"))
    assert ruta == resultado["objeto"]
    assert atributos["grabbable"] is True  # llega a la mochila
    assert "uses" not in atributos  # sin límite de usos
    # Al usarlo, el juego le pone al Gaturro los `attr_*`: `level` es el JSON con las tres habilidades.
    habilidades = json.loads(atributos["attr_level"])
    assert set(habilidades) == {"social", "competitive", "explorer"}
    assert sum(habilidades.values()) == EXPERIENCIA[nivel]


def test_el_objeto_de_mochila_rechaza_lo_que_no_es_un_nivel(nucleo):
    assert nucleo.objeto_de_nivel(100)["ok"] is False
