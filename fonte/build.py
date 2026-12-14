#!/usr/bin/env python3
"""Gera index.html e politica-de-privacidade.html a partir dos templates.

Edite as constantes abaixo e rode:  python3 build.py
"""
import base64, datetime, html, json, re, urllib.parse, pathlib

HERE = pathlib.Path(__file__).parent

# ---------------- CONFIGURAÇÃO ----------------
WHATSAPP = "5531972300830"
WHATSAPP_FMT = "(31) 97230-0830"
IG = "https://www.instagram.com/dra_luanadutra?igsh=MTZtMW9ueTcwZW1scQ=="
SITE_URL = "https://www.SEU-DOMINIO.com.br/"      # troque pelo domínio real
# Link de agenda: deixe vazio para usar o WhatsApp. Se houver agenda online
# (Calendly, Google Agenda, sistema da clínica), cole a URL aqui.
AGENDA_URL = ""
AGENDA_MSG = "Olá, Dra. Luana! Vim pelo site e gostaria de agendar uma avaliação."
# ------------------------------------------------

FAQ = [
    ("A avaliação é necessária antes de qualquer procedimento?",
     "Sim. É na avaliação que a Dra. Luana analisa seu rosto e seu sorriso, confirma a indicação, explica alternativas, cuidados e riscos e monta um plano individual."),
    ("A harmonização deixa o rosto artificial?",
     "O planejamento busca proporção e naturalidade, realçando o que já é seu. Cada organismo responde de uma forma, por isso os resultados variam de pessoa para pessoa."),
    ("Qual a diferença entre botox e preenchimento?",
     "O botox (toxina botulínica) relaxa a musculatura e suaviza linhas de expressão. O preenchimento com ácido hialurônico repõe volume e contorno em pontos definidos. Muitas vezes se complementam, e a indicação sai da avaliação."),
    ("Clareamento a laser ou caseiro: qual escolher?",
     "O clareamento a laser é feito no consultório, com ativação por luz. O caseiro usa moldeiras personalizadas e gel de uso domiciliar, com supervisão da dentista. A escolha depende da cor inicial dos dentes, da sensibilidade e da sua rotina, e é definida na avaliação."),
    ("O que é gengivoplastia e quando é indicada?",
     "É a remodelação da gengiva para equilibrar o desenho do sorriso. Só é indicada após exame clínico, quando há desproporção entre gengiva, dentes e lábios."),
    ("Rinomodelação substitui a cirurgia de nariz?",
     "A rinomodelação usa preenchedor para ajustar contorno e projeção, sem cirurgia. Ela tem indicações e limites, e é na avaliação que se conversa sobre o que é possível no seu caso."),
    ("Em quais cidades vocês atendem?",
     "São cinco unidades na Grande Belo Horizonte: Belo Horizonte (duas unidades), Contagem, Santa Luzia e Vespasiano. Ao agendar, você escolhe a mais conveniente."),
    ("Como faço para agendar?",
     "Pelo botão de agendamento ou pelo WhatsApp %s. A equipe confirma unidade, dia e horário." % WHATSAPP_FMT),
]


def wa(msg):
    return "https://wa.me/%s?text=%s" % (WHATSAPP, urllib.parse.quote(msg, safe=""))


def esc_attr(s):
    return html.escape(s, quote=True)


def build():
    photo = (HERE / "foto_small.b64").read_text().strip()
    photo_uri = "data:image/jpeg;base64," + photo
    import base64, json, glob, os
    _ci = {}
    for f in sorted(glob.glob(str(HERE / "img" / "casos" / "*-antes.jpg"))):
        k = os.path.basename(f)[:-len("-antes.jpg")]
        g = f.replace("-antes.jpg", "-depois.jpg")
        if os.path.exists(g):
            _ci[k] = ["data:image/jpeg;base64," + base64.b64encode(open(x, "rb").read()).decode() for x in (f, g)]
    case_json = json.dumps(_ci)
    bg_uri = "data:image/jpeg;base64," + (HERE / "bg_small.b64").read_text().strip()
    agenda = AGENDA_URL or wa(AGENDA_MSG)

    faq_html = "\n".join(
        '      <details class="faq"><summary>%s</summary><div class="ans">%s</div></details>'
        % (html.escape(q), html.escape(a)) for q, a in FAQ)
    faq_ld = json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]
    }, ensure_ascii=False)
    faq_ld = faq_ld.replace("</", "<\\/")

    def page(name_in, name_out):
        t = (HERE / name_in).read_text(encoding="utf-8")
        t = re.sub(r"\{\{WA\|(.*?)\}\}", lambda m: esc_attr(wa(m.group(1))), t)
        rep = {
            "{{AGENDA}}": esc_attr(agenda), "{{WHATSAPP_FMT}}": WHATSAPP_FMT,
            "{{WHATSAPP}}": WHATSAPP, "{{IG}}": IG, "{{SITE_URL}}": SITE_URL,
            "{{YEAR}}": str(datetime.date.today().year),
            "{{PHOTO}}": photo_uri, "{{BGPHOTO}}": bg_uri, "{{CASEIMGS}}": case_json, "{{FAQ_HTML}}": faq_html, "{{FAQ_JSONLD}}": faq_ld,
        }
        for k, v in rep.items():
            t = t.replace(k, v)
        left = re.findall(r"\{\{[A-Z_|]+", t)
        assert not left, "placeholders sem substituir: %s" % left
        (HERE / name_out).write_text(t, encoding="utf-8")
        print(name_out, len(t) // 1024, "KB")

    page("template.html", "index.html")
    page("privacidade-template.html", "politica-de-privacidade.html")

    (HERE / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nDisallow: /iniciar-servidor.py\nSitemap: %ssitemap.xml\n" % SITE_URL)
    today = datetime.date.today().isoformat()
    (HERE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        '  <url><loc>%s</loc><lastmod>%s</lastmod><priority>1.0</priority></url>\n'
        '  <url><loc>%spolitica-de-privacidade.html</loc><lastmod>%s</lastmod><priority>0.3</priority></url>\n</urlset>\n'
        % (SITE_URL, today, SITE_URL, today))


if __name__ == "__main__":
    build()
