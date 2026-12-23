#!/usr/bin/env python3
"""Trava do catálogo de follow-up (New Life, 23/12/2026).

Em 18/12 uma rotina gravou uma cópia antiga do dados.json e 28 vídeos sumiram da tela dos corretores. Aqui, a cada envio, o
catálogo novo é comparado com o anterior: vídeo que sumiu e ainda tem arquivo (ou link) volta para o lugar.
Remoção de propósito: escrever [remover] na mensagem do commit.

uso: guarda_catalogo.py <dados_antes.json> <dados.json> [pasta do site]   (grava em dados.json; saída 0 = nada a fazer, 10 = consertou)
"""
import hashlib, json, os, sys


def ler(p):
    try:
        d = json.load(open(p, encoding="utf-8"))
        return d if isinstance(d, dict) and isinstance(d.get("videos"), list) else None
    except (OSError, ValueError):
        return None


def existe(v, raiz):
    return bool(v.get("video")) or os.path.exists(os.path.join(raiz, "videos", f"{v['slug']}.mp4"))


def consertar(antes, agora, raiz):
    """Devolve (catálogo, slugs devolvidos). A ordem de antes vale para os que voltam; o que é novo ou foi editado fica como veio."""
    if antes is None:
        return agora, []
    if agora is None:
        return antes, ["(arquivo ilegível: voltou inteiro)"]
    tem = {v.get("slug") for v in agora["videos"]}
    fim, voltou, pos = list(agora["videos"]), [], {v.get("slug"): i for i, v in enumerate(antes["videos"])}
    for v in antes["videos"]:
        if v.get("slug") in tem or not existe(v, raiz):
            continue
        # entra logo antes do primeiro vídeo que vinha depois dele
        onde = next((i for i, w in enumerate(fim) if pos.get(w.get("slug"), -1) > pos[v["slug"]]), len(fim))
        fim.insert(onde, v); voltou.append(v["slug"])
    if not voltou:
        return agora, []
    versao = hashlib.sha1(json.dumps(fim, ensure_ascii=False).encode()).hexdigest()[:10]
    return {**agora, "videos": fim, "versao": versao}, voltou


if __name__ == "__main__":
    a, d = sys.argv[1], sys.argv[2]
    raiz = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.abspath(d))
    cat, voltou = consertar(ler(a), ler(d), raiz)
    if not voltou:
        print("catálogo completo:", len(cat["videos"]) if cat else "sem arquivo"); sys.exit(0)
    json.dump(cat, open(d, "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(d, "a").write("\n")
    print(f"devolvidos {len(voltou)}: {', '.join(voltou)} | total {len(cat['videos'])}"); sys.exit(10)
