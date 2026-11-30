"""Exportar el Gaturro con su Look como dibujo para editar (SVG sin clones, filtros ni nada de FFDec)."""
import xml.etree.ElementTree as ET

from mgitems.dibujo_editable import para_editar
from test_gaturro import SVG, exportador, fuente, nucleo  # noqa: F401 (fixtures)

INKSCAPE = "{http://www.inkscape.org/namespaces/inkscape}label"
XLINK = "{http://www.w3.org/1999/xlink}href"


def exportado(nucleo, tmp_path, partes, colores=None, emote=None) -> tuple[dict, ET.Element]:
    ruta = tmp_path / "dibujo" / "Mi Gaturro.svg"
    resultado = nucleo.exportar_dibujo(partes, colores, emote, str(ruta))
    return resultado, ET.parse(ruta).getroot() if ruta.exists() else None


def test_guarda_un_svg_del_gaturro_con_su_look(nucleo, tmp_path):
    resultado, dibujo = exportado(nucleo, tmp_path, {"cloth": "clothes1.buzo1_on"})

    assert resultado["ok"] and resultado["ruta"].endswith("Mi Gaturro.svg")
    assert dibujo.tag == f"{SVG}svg"
    assert any(e.attrib.get(INKSCAPE) == "cloth" for e in dibujo.iter())


def test_no_tiene_clones_cada_forma_es_suya(nucleo, tmp_path):
    _, dibujo = exportado(nucleo, tmp_path, {"cloth": "clothes1.buzo1_on"})

    assert not list(dibujo.iter(f"{SVG}use"))
    assert not [e for e in dibujo.iter() if XLINK in e.attrib or "href" in e.attrib]
    assert not [e for e in dibujo.iter() if any("free-decompiler" in a for a in e.attrib)]


def test_los_colores_del_jugador_quedan_como_relleno(nucleo, tmp_path):
    _, dibujo = exportado(nucleo, tmp_path, {"cloth": "clothes1.buzo1_on"}, {"color1": "#3366CC"})

    assert not [e for e in dibujo.iter() if "filter" in e.attrib]
    assert not list(dibujo.iter(f"{SVG}filter"))
    pelaje = [e for e in dibujo.iter() if e.attrib.get(INKSCAPE) == "color1"]
    assert len(pelaje) == 2  # el de la cabeza y el de la Pieza
    for clip in pelaje:
        assert {p.attrib["fill"] for p in clip.iter(f"{SVG}path")} == {"#3366CC"}
    # Las otras formas que usaban el mismo dibujo siguen con el suyo.
    assert "#ffcc00" in {p.attrib.get("fill") for p in dibujo.iter(f"{SVG}path")}


def test_cada_capa_lleva_el_nombre_que_le_da_el_juego(nucleo, tmp_path):
    _, dibujo = exportado(nucleo, tmp_path, {})

    nombres = {e.attrib.get(INKSCAPE) for e in dibujo.iter()}
    assert {"head", "belly", "arm1", "orejas"} <= nombres
    ids = [e.attrib["id"] for e in dibujo.iter() if "id" in e.attrib]
    assert len(ids) == len(set(ids))


def test_lo_que_algo_usa_por_su_id_no_cambia_de_nombre():
    # FFDec a veces deja el filtro de una Pieza (un resplandor) dentro del dibujo y no en <defs>.
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><g id="p1_brillo">'
           '<filter id="p1_filter0"><feGaussianBlur stdDeviation="2"/></filter>'
           '<path filter="url(#p1_filter0)" d="M0 0 L5 5" fill="#fff"/></g><defs/></svg>')

    dibujo = ET.fromstring(para_editar(svg))

    assert [e.attrib["id"] for e in dibujo.iter(f"{SVG}filter")] == ["p1_filter0"]
    assert [e.attrib.get(INKSCAPE) for e in dibujo.iter(f"{SVG}g")] == ["brillo"]


def test_lo_que_no_se_pudo_dibujar_se_avisa(nucleo, tmp_path):
    resultado, _ = exportado(nucleo, tmp_path, {"hats": "costumes.noExiste_on", "capeExtra": "clothes1.capa1_on"})

    assert resultado["ok"]
    assert sorted(resultado["afuera"]) == ["clothes1.capa1_on", "costumes.noExiste_on"]


def test_sin_gaturro_no_guarda_nada(tmp_path, nucleo):
    resultado, dibujo = exportado(nucleo, tmp_path, "no es un Look")

    assert not resultado["ok"] and dibujo is None
