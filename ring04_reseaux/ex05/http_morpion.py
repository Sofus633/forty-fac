"""Ring 04 - ex05 (BONUS): Protocole HTTP/1.1 & Routeur URL Morpion sans etat."""

from __future__ import annotations


def parse_http_request(raw: str) -> dict:
    """Parse une requete HTTP/1.1 brute (separee par '\\r\\n').

    Retourne {'method': str, 'path': str, 'version': str, 'headers': dict[str, str]}
    avec les noms d'en-tetes en minuscules.
    Leve ValueError si la requete est mal formee.
    """
    raise NotImplementedError("TODO")


def build_http_response(
    status_code: int,
    reason: str,
    body: str,
    content_type: str = "text/html; charset=utf-8",
) -> str:
    """Construit une reponse HTTP/1.1 valide avec '\\r\\n' et Content-Length exact en octets UTF-8.

    Leve ValueError si status_code hors [100, 599] ou reason vide.
    """
    raise NotImplementedError("TODO")


def parse_morpion_url(path: str) -> dict:
    """Parse une URL de morpion sans etat `/morpion/<turn>/<c0>/.../<c8>` (TD8 Q6).

    Valide turn dans {'X', 'O'} et les 9 cases dans {'X', 'O', '_'}.
    Retourne {'turn': str, 'board': list[str], 'winner': str | None, 'status': str}
    ou status vaut 'win', 'draw' ou 'ongoing'.
    Leve ValueError si l'URL est invalide.
    """
    raise NotImplementedError("TODO")


def render_morpion_html(state: dict) -> str:
    """Genere une page HTML minimale pour l'etat de morpion sans etat (TD8 Q6).

    Lorsque status == 'ongoing', chaque case vide '_' doit contenir un lien
    cliquable `/morpion/<next_turn>/<c0>/.../<c8>` jouant le coup du joueur courant.
    """
    raise NotImplementedError("TODO")
