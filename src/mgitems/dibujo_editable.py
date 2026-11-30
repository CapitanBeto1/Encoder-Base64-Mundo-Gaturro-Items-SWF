"""El Gaturro dibujado (`gaturro.componer`) pasado a un dibujo para editar en Inkscape, Illustrator o Affinity.

El SVG de la vista previa está armado como lo exporta FFDec: cada clip es un `<use>` (un clon) de un dibujo de
`<defs>`, y los clips de color se pintan con un filtro. Así se ve bien, pero en un editor cada forma es un clon que
no se puede tocar sin cambiar todas las demás, y el color está en un filtro, no en la forma. Acá:

- cada `<use>` pasa a ser un grupo con su propia copia del dibujo (sin clones);
- los clips de color quedan rellenos del color del jugador, sin filtro (el juego los pinta enteros, igual);
- cada grupo lleva de nombre el del clip en el juego (`head`, `belly`, `color1`…) o la Parte del cuerpo de su
  Pieza (`cloth`, `hats`…), que los editores muestran en la lista de capas;
- se sacan los atributos de FFDec y lo que solo usa la vista previa.
"""

import copy
import re
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
INKSCAPE = "http://www.inkscape.org/namespaces/inkscape"
_FFDEC = "https://www.free-decompiler.com/flash"
_HREF = (f"{{{XLINK}}}href", "href")
_LABEL = f"{{{INKSCAPE}}}label"
_FILTRO_DE_COLOR = re.compile(r"url\(#(mg-color\d)\)")
_PREFIJO_DE_PIEZA = re.compile(r"^p(?:\d+|e)_")
_REFERENCIA = re.compile(r'url\(#([^)]+)\)|href="#([^"]+)"')
# Cuánto se agranda al abrirlo en un editor (el Gaturro mide unos 80 × 100): es un dibujo, se puede achicar sin perder.
_AUMENTO = 4
_SIN_RELLENO = {"none", "transparent"}

ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)
ET.register_namespace("inkscape", INKSCAPE)


def para_editar(svg: str) -> str:
    """El SVG del Gaturro (`gaturro.componer`) como dibujo para editar."""
    raiz = ET.fromstring(svg)
    definiciones = {e.attrib["id"]: e for defs in raiz.iter(f"{{{SVG}}}defs") for e in defs if "id" in e.attrib}
    colores = {id_: flood.attrib.get("flood-color", "#000000") for id_, filtro in definiciones.items()
               if id_.startswith("mg-color") and (flood := filtro.find(f"{{{SVG}}}feFlood")) is not None}

    _sin_clones(raiz, definiciones, set())
    for defs in raiz.iter(f"{{{SVG}}}defs"):  # lo que se copió y los filtros de color ya no hacen falta
        for e in list(defs):
            if e.tag == f"{{{SVG}}}g" or e.attrib.get("id") in colores:
                defs.remove(e)
    _pintar(raiz, colores)
    _nombrar(raiz)
    _limpiar(raiz)

    caja = [float(n) for n in raiz.attrib.get("viewBox", "").replace(",", " ").split()]
    if len(caja) == 4:
        raiz.attrib["width"], raiz.attrib["height"] = f"{caja[2] * _AUMENTO:g}", f"{caja[3] * _AUMENTO:g}"
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(raiz, encoding="unicode")


def _sin_clones(elemento: ET.Element, definiciones: dict, copiando: set) -> None:
    """Cambia cada `<use>` de adentro de `elemento` por un grupo con una copia de lo que clonaba."""
    for i, hijo in enumerate(list(elemento)):
        if hijo.tag != f"{{{SVG}}}use":
            _sin_clones(hijo, definiciones, copiando)
            continue
        referencia = next((hijo.attrib[h] for h in _HREF if h in hijo.attrib), "").removeprefix("#")
        original = definiciones.get(referencia)
        grupo = ET.Element(f"{{{SVG}}}g", {k: v for k, v in hijo.attrib.items()
                                           if k not in _HREF and k not in ("x", "y", "width", "height")})
        x, y = hijo.attrib.get("x"), hijo.attrib.get("y")
        if x or y:
            grupo.attrib["transform"] = f'{grupo.attrib.get("transform", "")} translate({x or 0}, {y or 0})'.strip()
        if original is not None and referencia not in copiando:  # (un dibujo que se clona a sí mismo no se copia)
            copia = copy.deepcopy(original)
            copia.attrib.pop("id", None)
            if copia.tag == f"{{{SVG}}}g" and len(copia.attrib) == 0:
                grupo.extend(list(copia))
            else:
                grupo.append(copia)
            _sin_clones(grupo, definiciones, copiando | {referencia})
        elemento.remove(hijo)
        elemento.insert(i, grupo)


def _pintar(elemento: ET.Element, colores: dict, color: str | None = None) -> None:
    """Rellena del color de su filtro todo lo que está adentro de un clip de color, y le saca el filtro."""
    if (filtro := _FILTRO_DE_COLOR.fullmatch(elemento.attrib.get("filter", ""))) and filtro[1] in colores:
        color = colores[filtro[1]]
        del elemento.attrib["filter"]
    if color:
        for propiedad in ("fill", "stroke"):
            if elemento.attrib.get(propiedad, "none") not in _SIN_RELLENO:
                elemento.attrib[propiedad] = color
    for hijo in elemento:
        _pintar(hijo, colores, color)


def _nombrar(raiz: ET.Element) -> None:
    """El nombre del juego de cada clip, como nombre de capa y como id (único: los editores los piden así)."""
    # Lo que algo usa por su id (un filtro, un degradado… que FFDec deja a veces dentro del dibujo) se queda como está.
    referidos = {a or b for a, b in _REFERENCIA.findall(ET.tostring(raiz, encoding="unicode"))}
    usados = referidos | {e.attrib["id"] for defs in raiz.iter(f"{{{SVG}}}defs") for e in defs.iter() if "id" in e.attrib}
    dentro_de_defs = {id(e) for defs in raiz.iter(f"{{{SVG}}}defs") for e in defs.iter()}
    for e in raiz.iter():
        if id(e) in dentro_de_defs or e is raiz or e.attrib.get("id") in referidos:
            continue
        nombre = e.attrib.pop("data-parte", None) or _PREFIJO_DE_PIEZA.sub("", e.attrib.pop("id", ""))
        e.attrib.pop("id", None)
        if not nombre:
            continue
        e.attrib[_LABEL] = nombre
        unico, n = nombre, 1
        while unico in usados:
            n += 1
            unico = f"{nombre}-{n}"
        usados.add(unico)
        e.attrib["id"] = unico


def _limpiar(raiz: ET.Element) -> None:
    for e in raiz.iter():
        for clave in [k for k in e.attrib if k.startswith(f"{{{_FFDEC}}}") or k.startswith("data-")]:
            del e.attrib[clave]
