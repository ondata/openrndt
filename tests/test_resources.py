"""Test del modulo resources (estrazione + check endpoint)."""

from __future__ import annotations

import socket

import httpx
import respx

from openrndt import resources as resources_module
from openrndt.resources import _MAX_REDIRECTS, check_resources, extract_resources


def test_extract_resources_dedup_and_filter_non_resource_links(item_response_json):
    rows = extract_resources(item_response_json)
    assert rows == [
        {
            "type": "WMS",
            "url": "https://wms.cartografia.agenziaentrate.gov.it/inspire/wms/ows01.php?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetCapabilities",
            "source": "resources_nst",
        },
        {
            "type": "WFS",
            "url": "https://wfs.cartografia.agenziaentrate.gov.it/inspire/wfs/owfs01.php?SERVICE=WFS&REQUEST=GetCapabilities&VERSION=2.0.0",
            "source": "resources_nst",
        },
    ]


def test_extract_resources_infers_from_links_when_dctype_missing():
    payload = {
        "_source": {},
        "links": [
            {"rel": "related", "href": "https://example.test/geoserver/wms?service=WMS&request=GetCapabilities"},
            {"rel": "enclosure", "href": "https://example.test/export.zip"},
            {"rel": "alternate", "href": "https://example.test/item/123"},
        ],
    }
    rows = extract_resources(payload)
    assert rows == [
        {
            "type": "WMS",
            "url": "https://example.test/geoserver/wms?service=WMS&request=GetCapabilities",
            "source": "links",
        },
        {
            "type": "download",
            "url": "https://example.test/export.zip",
            "source": "links",
        },
    ]


def test_extract_resources_normalizes_kind_and_skips_generic_link():
    payload = {
        "_source": {"links_s": ["https://example.test/landing"]},
        "links": [
            {"rel": "related", "dctype": "download", "href": "https://example.test/data.gpkg"},
            {"rel": "related", "dctype": "LINK", "href": "https://example.test/page"},
        ],
    }
    rows = extract_resources(payload)
    assert rows == [{"type": "download", "url": "https://example.test/data.gpkg", "source": "links"}]


@respx.mock
def test_check_resources_adds_http_status():
    respx.head("https://ok.test/wms?service=WMS").mock(return_value=httpx.Response(200))
    respx.head("https://bad.test/wfs?service=WFS").mock(return_value=httpx.Response(503))
    respx.get("https://bad.test/wfs?service=WFS").mock(return_value=httpx.Response(503))
    rows = [
        {"type": "WMS", "url": "https://ok.test/wms?service=WMS", "source": "links_s"},
        {"type": "WFS", "url": "https://bad.test/wfs?service=WFS", "source": "links_s"},
    ]
    checked = check_resources(rows, timeout=1)
    assert checked[0]["status_code"] == 200
    assert checked[0]["ok"] is True
    assert checked[0]["method"] == "HEAD"
    assert checked[0]["error"] is None
    assert checked[0]["redirect_url"] is None
    assert checked[1]["status_code"] == 503
    assert checked[1]["ok"] is False
    # HEAD fallito -> riprova in GET, che conferma il 503.
    assert checked[1]["method"] == "GET"
    assert checked[1]["error"] is None
    assert checked[1]["redirect_url"] is None


@respx.mock
def test_check_resources_handles_network_errors():
    respx.head("https://down.test/wms?service=WMS").mock(side_effect=httpx.ConnectError("down"))
    respx.get("https://down.test/wms?service=WMS").mock(side_effect=httpx.ConnectError("down"))
    checked = check_resources(
        [{"type": "WMS", "url": "https://down.test/wms?service=WMS", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["ok"] is False
    assert checked[0]["status_code"] is None
    assert checked[0]["error"] == "ConnectError"
    # HEAD fallita per rete → riprovato in GET: è l'ultimo metodo tentato
    assert checked[0]["method"] == "GET"


@respx.mock
def test_check_resources_falls_back_to_streaming_get_when_head_not_allowed():
    respx.head("https://fallback.test/data.zip").mock(return_value=httpx.Response(405))
    respx.get("https://fallback.test/data.zip").mock(return_value=httpx.Response(200))
    checked = check_resources(
        [{"type": "download", "url": "https://fallback.test/data.zip", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["status_code"] == 200
    assert checked[0]["ok"] is True
    assert checked[0]["method"] == "GET"
    assert checked[0]["error"] is None
    assert checked[0]["redirect_url"] is None


def test_check_resources_blocks_private_hosts():
    checked = check_resources(
        [{"type": "download", "url": "http://127.0.0.1:8080/data.zip", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["ok"] is False
    assert checked[0]["status_code"] is None
    assert checked[0]["error"] == "url-blocked:loopback-not-allowed"
    assert checked[0]["method"] == "HEAD"


def test_check_resources_blocks_dns_resolving_to_private_ip(monkeypatch):
    def _fake_getaddrinfo(host: str, port: object, proto: int):  # type: ignore[no-untyped-def]
        assert host == "evil.test"
        assert proto == socket.IPPROTO_TCP
        return [(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("127.0.0.1", 0))]

    monkeypatch.setattr(socket, "getaddrinfo", _fake_getaddrinfo)
    checked = check_resources(
        [{"type": "WMS", "url": "https://evil.test/service", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["ok"] is False
    assert checked[0]["status_code"] is None
    assert checked[0]["error"] == "url-blocked:dns-resolves-to-loopback-not-allowed"


@respx.mock
def test_check_resources_allows_dns_resolving_to_public_ip(monkeypatch):
    def _fake_getaddrinfo(host: str, port: object, proto: int):  # type: ignore[no-untyped-def]
        assert host == "public.test"
        return [(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("93.184.216.34", 0))]

    monkeypatch.setattr(socket, "getaddrinfo", _fake_getaddrinfo)
    respx.head("https://public.test/service").mock(return_value=httpx.Response(200))
    checked = check_resources(
        [{"type": "WMS", "url": "https://public.test/service", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["ok"] is True
    assert checked[0]["status_code"] == 200
    assert checked[0]["error"] is None


@respx.mock
def test_check_resources_falls_back_to_get_when_head_is_rejected():
    # WMS/WFS reali rispondono 403/500 a HEAD ma 200 a GET: senza fallback
    # il comando dichiarerebbe rotti endpoint funzionanti.
    respx.head("https://wms.test/ows").mock(return_value=httpx.Response(500))
    respx.get("https://wms.test/ows").mock(return_value=httpx.Response(200))
    respx.head("https://wfs.test/ows").mock(return_value=httpx.Response(403))
    respx.get("https://wfs.test/ows").mock(return_value=httpx.Response(200))
    checked = check_resources(
        [
            {"type": "WMS", "url": "https://wms.test/ows", "source": "links_s"},
            {"type": "WFS", "url": "https://wfs.test/ows", "source": "links_s"},
        ],
        timeout=1,
    )
    assert [r["ok"] for r in checked] == [True, True]
    assert [r["status_code"] for r in checked] == [200, 200]
    assert [r["method"] for r in checked] == ["GET", "GET"]


@respx.mock
def test_check_resources_keeps_get_status_when_endpoint_is_really_down():
    respx.head("https://gone.test/ows").mock(return_value=httpx.Response(404))
    respx.get("https://gone.test/ows").mock(return_value=httpx.Response(404))
    checked = check_resources(
        [{"type": "WMS", "url": "https://gone.test/ows", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["ok"] is False
    assert checked[0]["status_code"] == 404
    assert checked[0]["method"] == "GET"


def test_check_resources_blocks_cgnat_and_other_non_global_ranges():
    # 100.64.0.0/10 non è né is_private né is_reserved: serve il catch-all su is_global.
    checked = check_resources(
        [{"type": "WMS", "url": "http://100.64.0.1/service", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["ok"] is False
    assert checked[0]["status_code"] is None
    assert checked[0]["error"] == "url-blocked:non-global-address-not-allowed"


def test_check_resources_blocks_when_dns_resolution_fails(monkeypatch):
    def _fake_getaddrinfo(host: str, port: object, proto: int):  # type: ignore[no-untyped-def]
        raise socket.gaierror("temporary failure in name resolution")

    monkeypatch.setattr(socket, "getaddrinfo", _fake_getaddrinfo)
    checked = check_resources(
        [{"type": "WMS", "url": "https://unresolvable.test/service", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["ok"] is False
    assert checked[0]["status_code"] is None
    assert checked[0]["error"] == "url-blocked:dns-resolution-failed"


@respx.mock
def test_check_resources_blocks_redirect_to_non_public_host():
    respx.head("https://redir.test/service").mock(
        return_value=httpx.Response(302, headers={"Location": "http://169.254.1.10/internal"})
    )
    checked = check_resources(
        [{"type": "WMS", "url": "https://redir.test/service", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["status_code"] == 302
    # 3xx verso host non pubblico: non seguito, ok=False con errore esplicito.
    assert checked[0]["ok"] is False
    assert checked[0]["redirect_url"] == "http://169.254.1.10/internal"
    assert checked[0]["error"] == "redirect-blocked:link-local-not-allowed"
    assert checked[0]["redirected"] is False
    # `final_url` è l'ultimo URL davvero probato, non la destinazione rifiutata.
    assert checked[0]["final_url"] == "https://redir.test/service"


@respx.mock
def test_check_resources_follows_redirect_to_public_host():
    respx.head("https://redir.test/service").mock(
        return_value=httpx.Response(301, headers={"Location": "https://final.test/wms?service=WMS"})
    )
    respx.head("https://final.test/wms?service=WMS").mock(return_value=httpx.Response(200))
    checked = check_resources(
        [{"type": "WMS", "url": "https://redir.test/service", "source": "links_s"}],
        timeout=1,
    )
    row = checked[0]
    # http→https reale: il 301 non è più dichiarato rotto, la probe segue e verifica.
    assert row["ok"] is True
    assert row["status_code"] == 200
    assert row["final_url"] == "https://final.test/wms?service=WMS"
    assert row["redirected"] is True
    assert row["redirect_count"] == 1
    assert row["redirect_url"] == "https://final.test/wms?service=WMS"
    assert isinstance(row["latency_ms"], int)


@respx.mock
def test_check_resources_stops_after_max_redirects():
    def _chain(request: httpx.Request) -> httpx.Response:
        from urllib.parse import urlparse

        path = urlparse(str(request.url)).path
        n = int(path.lstrip("/") or "0")
        return httpx.Response(302, headers={"Location": f"/{n + 1}"})

    respx.route(host="chain.test", method="HEAD").mock(side_effect=_chain)
    checked = check_resources(
        [{"type": "WMS", "url": "https://chain.test/0", "source": "links_s"}],
        timeout=1,
    )
    row = checked[0]
    assert row["error"] == "too-many-redirects"
    assert row["redirect_count"] == _MAX_REDIRECTS
    assert row["ok"] is False


@respx.mock
def test_check_resources_reports_latency(monkeypatch):
    """`latency_ms` è in millisecondi: `perf_counter` conta secondi."""
    respx.head("https://latency.test/wms").mock(return_value=httpx.Response(200))
    ticks = iter([10.0, 10.25])  # 250 ms di probe

    class _FakeTime:
        # Solo il `time` di resources: patchare il modulo globale romperebbe httpx.
        perf_counter = staticmethod(lambda: next(ticks))

    monkeypatch.setattr(resources_module, "time", _FakeTime)
    checked = check_resources(
        [{"type": "WMS", "url": "https://latency.test/wms", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["latency_ms"] == 250


@respx.mock
def test_check_resources_falls_back_to_get_when_head_connection_is_reset():
    # GeoServer dietro proxy: HEAD chiude la connessione, GET risponde 200.
    respx.head("https://reset.test/geoserver/wms").mock(side_effect=httpx.ReadError("reset"))
    respx.get("https://reset.test/geoserver/wms").mock(return_value=httpx.Response(200))
    checked = check_resources(
        [{"type": "WMS", "url": "https://reset.test/geoserver/wms", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["status_code"] == 200
    assert checked[0]["ok"] is True
    assert checked[0]["method"] == "GET"
    assert checked[0]["error"] is None


@respx.mock
def test_check_resources_does_not_retry_get_after_head_timeout():
    respx.head("https://slow.test/wms").mock(side_effect=httpx.ReadTimeout("slow"))
    get_route = respx.get("https://slow.test/wms").mock(return_value=httpx.Response(200))
    checked = check_resources(
        [{"type": "WMS", "url": "https://slow.test/wms", "source": "links_s"}],
        timeout=1,
    )
    assert checked[0]["ok"] is False
    assert checked[0]["error"] == "ReadTimeout"
    assert checked[0]["method"] == "HEAD"
    assert not get_route.called


# --- layer dei servizi WMS (issue #30) ---------------------------------------

from pathlib import Path  # noqa: E402

import pytest  # noqa: E402

from openrndt.resources import (  # noqa: E402
    capabilities_url,
    list_layers,
    parse_wms_capabilities,
    service_base_url,
    wms_layer_crs,
)

FIXTURES = Path(__file__).parent / "fixtures"
AGEA_ID = "r_emiro:2022-03-11T113115"
AGEA_WMS = "https://servizigis.regione.emilia-romagna.it/wms/agea2020_rgb"
AGEA_CAPS = f"{AGEA_WMS}?SERVICE=WMS&REQUEST=GetCapabilities"


def _caps(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def test_service_base_url_keeps_mapserver_map_param():
    url = "http://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/x.map&SERVICE=WMS&request=GetCapabilities&version=1.3.0"
    assert service_base_url(url) == "http://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/x.map"
    assert capabilities_url(url) == f"{service_base_url(url)}&SERVICE=WMS&REQUEST=GetCapabilities"
    assert capabilities_url(f"{AGEA_WMS}?request=GetCapabilities&service=WMS") == AGEA_CAPS


def test_parse_wms_capabilities_real_agea():
    caps = parse_wms_capabilities(_caps("wms_caps_agea2020_rgb.xml"))
    assert caps["version"] == "1.3.0"
    # `default` è il nome di uno stile, non di un layer
    assert [layer["name"] for layer in caps["layers"]] == ["Agea2020_RGB"]


def test_parse_wms_capabilities_real_pcn_mapserver():
    caps = parse_wms_capabilities(_caps("wms_caps_pcn_messina.xml"))
    names = [layer["name"] for layer in caps["layers"]]
    assert names == ["OI.ORTOIMMAGINICOLORE.ALLUVIONE.MESSINA.33", "OI.DATEVOLO.ALLUVIONE.MESSINA.33"]
    assert "EPSG:3857" in caps["layers"][0]["crs"]
    assert caps["layers"][0]["bbox"] == [15.3871, 38.0182, 15.5482, 38.1634]


CORS = {"Access-Control-Allow-Origin": "*"}


def _png(width: int, height: int) -> bytes:
    """Inizio di un PNG: firma e IHDR, quanto basta per misura e tipo."""
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + width.to_bytes(4, "big") + height.to_bytes(4, "big") + b"\x08\x06\x00\x00\x00"


WMS_111 = """<?xml version="1.0"?>
<!DOCTYPE WMT_MS_Capabilities SYSTEM "x.dtd" [ <!ELEMENT VendorSpecificCapabilities EMPTY> ]>
<WMT_MS_Capabilities version="1.1.1"><Capability>
<Layer><Title>Radice</Title><SRS>EPSG:32633</SRS>
  <LatLonBoundingBox minx="12" miny="37" maxx="16" maxy="39"/>
  <Layer><Name>gruppo</Name><Title>Gruppo</Title><inspire_vs:x/>
    <Layer><Name>foglia</Name><SRS>CRS:84</SRS></Layer>
  </Layer>
</Layer></Capability></WMT_MS_Capabilities>"""


def test_parse_wms_capabilities_111_inherits_and_repairs():
    # DOCTYPE con subset interno e prefisso non dichiarato: riparati come nel plugin
    caps = parse_wms_capabilities(WMS_111)
    assert caps["version"] == "1.1.1"
    gruppo, foglia = caps["layers"]
    assert (gruppo["name"], gruppo["group"], gruppo["crs"]) == ("gruppo", True, ["EPSG:32633"])
    assert (foglia["title"], foglia["crs"], foglia["bbox"]) == ("foglia", ["EPSG:32633", "CRS:84"], [12.0, 37.0, 16.0, 39.0])


def test_parse_wms_capabilities_service_exception():
    xml = '<ServiceExceptionReport version="1.3.0"><ServiceException>msShapefileOpen(): Unable to access file.</ServiceException></ServiceExceptionReport>'
    with pytest.raises(ValueError, match="Errore del servizio: msShapefileOpen"):
        parse_wms_capabilities(xml)
    with pytest.raises(ValueError, match="XML valido"):
        parse_wms_capabilities("<html><body>Not found")


@pytest.mark.parametrize(
    ("crs", "version", "expected"),
    [
        (["EPSG:25832", "EPSG:3857"], "1.3.0", "EPSG:3857"),
        (["EPSG:900913"], "1.1.1", "EPSG:3857"),
        (["EPSG:32633", "EPSG:4326"], "1.3.0", "EPSG:4326"),
        (["CRS:84", "EPSG:32633"], "1.1.1", "EPSG:32633"),  # CRS:84 solo in 1.3.0
        (["EPSG:25833"], "1.3.0", "EPSG:25833"),  # solo UTM: il plugin lo aggiunge lo stesso
        (["AUTO:42001"], "1.3.0", None),
    ],
)
def test_wms_layer_crs_follows_plugin_rule(crs, version, expected):
    assert wms_layer_crs({"crs": crs}, version) == expected


@respx.mock
def test_list_layers_one_service_per_base_url():
    route = respx.get(AGEA_CAPS).mock(
        return_value=httpx.Response(200, text=_caps("wms_caps_agea2020_rgb.xml"), headers=CORS)
    )
    rows = list_layers(
        AGEA_ID,
        [
            {"type": "WMS", "url": f"{AGEA_WMS}?request=GetCapabilities&service=WMS", "source": "resources_nst"},
            {"type": "WMS", "url": AGEA_WMS.replace("https", "http"), "source": "links_s"},
            {"type": "WFS", "url": "https://example.test/wfs", "source": "links_s"},
        ],
        timeout=1,
    )
    assert route.call_count == 1
    assert rows == [
        {
            "service": AGEA_WMS,
            "kind": "wms",
            "name": "Agea2020_RGB",
            "title": "Agea2020_RGB",
            "crs": "EPSG:3857",
            "tile_url": None,
            "cors": True,
            "geolibre_url": "https://web.geolibre.app/?plugin=openrndt-geolibre&rndt=r_emiro%3A2022-03-11T113115"
            "&rndtLayer=r_emiro%3A2022-03-11T113115~wms~Agea2020_RGB",
            "note": None,
            "error": None,
            "getmap": None,
            "getmap_error": None,
        }
    ]


@respx.mock
def test_list_layers_reports_errors_http_and_duplicate_names():
    respx.get("https://a.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(return_value=httpx.Response(500))
    respx.get("http://b.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, text=WMS_111.replace("<SRS>EPSG:32633</SRS>", "<SRS>AUTO:42001</SRS>"))
    )
    respx.get("https://c.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, text=WMS_111)
    )
    rows = list_layers(
        "x:1",
        [
            {"type": "WMS", "url": "https://a.test/wms", "source": "links_s"},
            {"type": "WMS", "url": "http://b.test/wms", "source": "links_s"},
            {"type": "WMS", "url": "https://c.test/wms", "source": "links_s"},
        ],
        timeout=1,
    )
    assert [(r["service"], r["name"], r["error"]) for r in rows] == [
        ("https://a.test/wms", None, "HTTP 500"),
        ("http://b.test/wms", "gruppo", None),
        ("http://b.test/wms", "foglia", None),
        ("https://c.test/wms", "gruppo", None),
        ("https://c.test/wms", "foglia", None),
    ]
    gruppo_b, foglia_b, gruppo_c, foglia_c = rows[1:]
    # nessun CRS utile: il plugin rifiuterebbe il layer
    assert gruppo_b["geolibre_url"] is None and gruppo_b["note"] == "nessun CRS che GeoLibre sa disegnare"
    # CRS:84 non vale in 1.1.1, AUTO nemmeno
    assert foglia_b["geolibre_url"] is None
    # nomi già visti: il plugin si ferma al primo servizio che li elenca
    assert gruppo_c["geolibre_url"] is None and "servizio precedente" in gruppo_c["note"]
    assert foglia_c["geolibre_url"] is None


@respx.mock
def test_list_layers_http_service_gets_note():
    respx.get("http://b.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, text=WMS_111, headers=CORS)
    )
    respx.get(url__regex=r"http://b\.test/wms\?.*REQUEST=GetMap").mock(return_value=httpx.Response(404))
    rows = list_layers("x:1", [{"type": "WMS", "url": "http://b.test/wms", "source": "links_s"}], timeout=1)
    assert rows[0]["geolibre_url"] is not None
    assert rows[0]["note"].startswith("servizio in http://")


GETMAP_C = r"https://c\.test/wms\?.*REQUEST=GetMap"


@respx.mock
def test_list_layers_without_cors_gives_no_link_and_no_probe():
    respx.get("https://c.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, text=WMS_111)  # solo 32633: senza CORS la prova non parte
    )
    probe = respx.get(url__regex=GETMAP_C).mock(return_value=httpx.Response(200, content=_png(64, 64), headers=CORS))
    rows = list_layers("x:1", [{"type": "WMS", "url": "https://c.test/wms", "source": "links_s"}], timeout=1)
    assert not probe.called
    assert all(r["cors"] is False and r["geolibre_url"] is None for r in rows)
    assert rows[1]["crs"] == "EPSG:32633"
    assert rows[1]["note"] == "il servizio non ha l'intestazione CORS: GeoLibre web non può leggerlo"


@respx.mock
def test_list_layers_probe_3857_draws():
    """Solo EPSG:32633 dichiarato, ma il server disegna in 3857: tutti i layer valgono come 3857."""
    respx.get("https://c.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, text=WMS_111, headers=CORS)
    )
    probe = respx.get(url__regex=GETMAP_C).mock(return_value=httpx.Response(200, content=_png(64, 64), headers=CORS))
    rows = list_layers("x:1", [{"type": "WMS", "url": "https://c.test/wms", "source": "links_s"}], timeout=1)
    assert probe.call_count == 1
    sent = probe.calls[0].request
    params = sent.url.params
    assert sent.headers["origin"] == "https://web.geolibre.app"
    # campione: il primo layer non di gruppo con bbox (foglia eredita quella della radice)
    assert (params["VERSION"], params["SRS"], params["LAYERS"], params["WIDTH"]) == ("1.1.1", "EPSG:3857", "foglia", "64")
    assert [(r["name"], r["crs"]) for r in rows] == [("gruppo", "EPSG:3857"), ("foglia", "EPSG:3857")]
    assert all(r["geolibre_url"] and "non dichiarato" in r["note"] for r in rows)
    from openrndt.resources import pick_map_layer

    assert pick_map_layer(rows, [], title="foglia")["name"] == "foglia"


@pytest.mark.parametrize(
    "answer",
    [
        httpx.Response(200, content=_png(64, 64)),  # immagine senza CORS
        httpx.Response(200, content=_png(500, 500), headers=CORS),  # immagine fissa (catasto AdE)
        httpx.Response(200, text="<ServiceExceptionReport/>", headers=CORS),  # CRS rifiutato
        httpx.Response(500, headers=CORS),
        httpx.Response(200, content=_png(64, 64)[:20], headers=CORS),  # PNG troncato prima della misura
    ],
)
@respx.mock
def test_list_layers_probe_3857_fails(answer):
    respx.get("https://c.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, text=WMS_111, headers=CORS)
    )
    respx.get(url__regex=GETMAP_C).mock(return_value=answer)
    rows = list_layers("x:1", [{"type": "WMS", "url": "https://c.test/wms", "source": "links_s"}], timeout=1)
    foglia = rows[1]
    assert foglia["crs"] == "EPSG:32633" and foglia["note"] is None
    from openrndt.resources import pick_map_layer

    assert pick_map_layer(rows, [], title="foglia") is None


def test_wms_probe_url_130_uses_crs():
    from openrndt.resources import wms_probe_url

    url = wms_probe_url("https://s.it/wms?map=x", "1.3.0", "a", [12.0, 41.5, 13.0, 42.5])
    params = httpx.URL(url).params
    assert params["map"] == "x" and params["CRS"] == "EPSG:3857" and "SRS" not in params
    minx, miny, maxx, maxy = (float(v) for v in params["BBOX"].split(","))
    assert round(maxx - minx) == 4000 and round(maxy - miny) == 4000
    assert round((minx + maxx) / 2) == 1391494  # 12,5° E in Web Mercator


def test_list_layers_blocks_private_hosts():
    rows = list_layers("x:1", [{"type": "WMS", "url": "http://127.0.0.1/wms", "source": "links_s"}], timeout=1)
    assert rows[0]["error"] == "url-blocked:loopback-not-allowed"


@respx.mock
def test_list_layers_blocks_redirect_to_private_host():
    respx.get("https://a.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(302, headers={"location": "http://10.0.0.1/caps"})
    )
    rows = list_layers("x:1", [{"type": "WMS", "url": "https://a.test/wms", "source": "links_s"}], timeout=1)
    assert rows[0]["error"].startswith("url-blocked:")


def test_parse_wms_capabilities_reads_declared_encoding():
    xml = """<?xml version="1.0" encoding="ISO-8859-1"?>
<WMS_Capabilities version="1.3.0"><Capability><Layer><CRS>EPSG:3857</CRS>
<Layer><Name>c</Name><Title>Città</Title></Layer></Layer></Capability></WMS_Capabilities>""".encode("latin-1")
    assert parse_wms_capabilities(xml)["layers"][0]["title"] == "Città"


def test_parse_wms_capabilities_repairs_without_breaking_declared_encoding():
    xml = """<?xml version="1.0" encoding="ISO-8859-1"?>
<WMS_Capabilities version="1.3.0"><Capability><Layer><CRS>EPSG:3857</CRS><foo:x/>
<Layer><Name>città</Name><Title>Città</Title></Layer></Layer></Capability></WMS_Capabilities>""".encode("latin-1")
    layer = parse_wms_capabilities(xml)["layers"][0]
    assert (layer["name"], layer["title"]) == ("città", "Città")


def test_parse_wms_capabilities_unknown_encoding_and_deep_nesting_are_value_errors():
    with pytest.raises(ValueError):
        parse_wms_capabilities(b'<?xml version="1.0" encoding="x-nope"?><a/>')
    deep = "<WMS_Capabilities version=\"1.3.0\"><Capability>" + "<Layer><Name>n</Name>" * 1200 + "</Layer>" * 1200
    with pytest.raises(ValueError):
        parse_wms_capabilities((deep + "</Capability></WMS_Capabilities>").encode())


@respx.mock
def test_list_layers_bad_service_is_an_error_row():
    respx.get("https://a.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, content=b'<?xml version="1.0" encoding="x-nope"?><a/>')
    )
    rows = list_layers("x:1", [{"type": "WMS", "url": "https://a.test/wms", "source": "links_s"}], timeout=1)
    assert rows[0]["name"] is None and rows[0]["error"]


@respx.mock
def test_list_layers_prefers_https_variant():
    route = respx.get("https://a.test/wms?SERVICE=WMS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, text=WMS_111)
    )
    rows = list_layers(
        "x:1",
        [
            {"type": "WMS", "url": "http://a.test/wms", "source": "links_s"},
            {"type": "WMS", "url": "https://a.test/wms?request=GetCapabilities", "source": "links_s"},
        ],
        timeout=1,
    )
    assert route.call_count == 1
    assert {r["service"] for r in rows} == {"https://a.test/wms"}
    assert all(r["note"] is None or "http://" not in r["note"] for r in rows)


def test_extract_resources_wmts_from_url_beats_declared_type():
    """AGEA: `url_type_s` "ImageServer" su un URL `…/ImageServer/WMTS?` → WMTS."""
    url = "https://geoportale.agea.gov.it/image/rest/services/AgEA/Ortofoto_AgEA_2022/ImageServer/WMTS?"
    payload = {"_source": {"resources_nst": [{"url_s": url, "url_type_s": "ImageServer"}], "links_s": [url]}}
    assert extract_resources(payload) == [{"type": "WMTS", "url": url, "source": "resources_nst"}]


@pytest.mark.parametrize(
    "url",
    [
        "https://x.it/arcgis/rest/services/A/MapServer/WMTS/1.0.0/WMTSCapabilities.xml",
        "https://idt2.regione.veneto.it/gwc/service/wmts",
        "https://geoservices.buergernetz.bz.it/mapproxy/service?REQUEST=GetCapabilities&SERVICE=WMTS",
    ],
)
def test_extract_resources_wmts_inferred_from_bare_urls(url):
    """URL nudi in `links_s`: WMTS dal path (anche prima dell'estensione `.xml`) o da `SERVICE=WMTS`."""
    assert extract_resources({"_source": {"links_s": [url]}})[0]["type"] == "WMTS"


def test_extract_resources_service_wms_on_wmts_host_stays_wms():
    """`wmts` nel nome host non conta: `SERVICE=WMS` resta WMS."""
    url = "https://wmtscatasto-gis.csi.it/mapproxy/service?request=GetCapabilities&service=WMS"
    assert extract_resources({"_source": {"links_s": [url]}})[0]["type"] == "WMS"


# --- layer dei servizi WMTS ---------------------------------------------------

from openrndt.resources import (  # noqa: E402
    best_matching_layer,
    parse_wmts_capabilities,
    plan_wmts_layer,
    preselected_name,
    upgrade_to_https,
    web_mercator_zooms,
    wmts_capabilities_url,
    wmts_probe_url,
)

AGEA22_ID = "agea:OI:DATEVOLO:m001+-++-+2026-09-25+12:42:55"
AGEA22_WMTS = "https://geoportale.agea.gov.it/image/rest/services/AgEA/Ortofoto_AgEA_2022/ImageServer/WMTS"
AGEA22_TEMPLATE = f"{AGEA22_WMTS}/tile/1.0.0/AgEA_Ortofoto_AgEA_2022/default/GoogleMapsCompatible/{{z}}/{{y}}/{{x}}"


def _wmts(name: str) -> dict:
    return parse_wmts_capabilities((FIXTURES / name).read_bytes())


def test_wmts_capabilities_url_static_xml_or_kvp():
    static = f"{AGEA22_WMTS}/1.0.0/WMTSCapabilities.xml"
    assert wmts_capabilities_url(static) == static
    assert wmts_capabilities_url(f"{AGEA22_WMTS}?") == f"{AGEA22_WMTS}?SERVICE=WMTS&REQUEST=GetCapabilities"


def test_wmts_agea_arcgis_restful_google_maps_compatible():
    """ArcGIS ImageServer: griglia GoogleMapsCompatible scelta prima di default028mm, template RESTful."""
    caps = _wmts("wmts_caps_agea2022.xml")
    layer = caps["layers"][0]
    assert layer["name"] == "AgEA_Ortofoto_AgEA_2022"
    assert layer["style"] == "default"
    plan = plan_wmts_layer(caps, layer)
    assert plan["ok"] and plan["set"] == "GoogleMapsCompatible"
    assert plan["template"] == AGEA22_TEMPLATE
    assert (plan["minzoom"], plan["maxzoom"]) == (0, 18)


def test_wmts_veneto_geowebcache_kvp_prefixed_ids():
    """GeoWebCache: `EPSG:900913` con id `EPSG:900913:<z>`, angolo arrotondato, solo GetTile KVP."""
    caps = _wmts("wmts_caps_veneto_gwc.xml")
    assert web_mercator_zooms(caps["sets"]["EPSG:900913"])[0] == "EPSG:900913:"
    gm, national = caps["layers"]
    plan = plan_wmts_layer(caps, gm)
    assert plan["ok"] and plan["set"] == "EPSG:900913"
    assert "REQUEST=GetTile" in plan["template"] and "TILEMATRIX=EPSG%3A900913%3A{z}" in plan["template"]
    assert plan["template"].startswith("http://idt2.regione.veneto.it/")  # come lo dichiara il server
    assert plan_wmts_layer(caps, national) == {"ok": False, "reason": "no-web-mercator", "systems": ["EPSG:3003"]}


def test_wmts_bolzano_zero_padded_ids_not_addressable():
    """MapProxy di Bolzano: `EPSG_3857` con id `00`, `01`…: GeoLibre non sa indirizzarli."""
    caps = _wmts("wmts_caps_bz_mapproxy.xml")
    assert web_mercator_zooms(caps["sets"]["EPSG_3857"]) == "matrix-ids"
    plan = plan_wmts_layer(caps, caps["layers"][0])
    assert plan["ok"] is False and plan["reason"] == "matrix-ids"
    assert "EPSG:3857" in plan["systems"]


def test_wmts_csi_utm_only():
    caps = _wmts("wmts_caps_csi_agea2015.xml")
    plan = plan_wmts_layer(caps, caps["layers"][0])
    assert plan == {"ok": False, "reason": "no-web-mercator", "systems": ["EPSG:32632"]}


def test_wmts_template_with_unfillable_placeholder():
    caps = _wmts("wmts_caps_agea2022.xml")
    layer = caps["layers"][0]
    layer["templates"] = [{"format": "image/png", "template": "https://x.it/{Time}/{TileMatrix}/{TileRow}/{TileCol}"}]
    assert plan_wmts_layer(caps, layer)["reason"] == "template"


def test_parse_wmts_capabilities_rejects_wms_and_exceptions():
    with pytest.raises(ValueError):
        parse_wmts_capabilities(_caps("wms_caps_agea2020_rgb.xml"))
    with pytest.raises(ValueError, match="Errore del servizio"):
        parse_wmts_capabilities("<ExceptionReport><Exception>boom</Exception></ExceptionReport>")


def test_upgrade_to_https_same_host_only():
    fetched = "https://idt2.regione.veneto.it/gwc/service/wmts?SERVICE=WMTS&REQUEST=GetCapabilities"
    assert upgrade_to_https("http://idt2.regione.veneto.it/gwc/service/wmts?x=1", fetched) == (
        "https://idt2.regione.veneto.it/gwc/service/wmts?x=1"
    )
    assert upgrade_to_https("http://altro.it/wmts", fetched) == "http://altro.it/wmts"
    assert upgrade_to_https("http://idt2.regione.veneto.it/a", fetched.replace("https", "http")).startswith("http://")


def test_wmts_probe_url_inside_extent():
    url = wmts_probe_url("https://t/{z}/{y}/{x}", [13.0, 38.0, 13.5, 38.3], 0, 18)
    assert url == "https://t/11/788/1099"


def test_preselected_name_and_best_matching_layer():
    assert preselected_name("https://a.it/wms?SERVICE=WMS&LAYERS=uno,due") == "uno"
    assert preselected_name("https://a.it/wms?SERVICE=WMS") is None
    layers = [{"name": "rv:ctr", "title": "Carta tecnica"}, {"name": "rv:orto", "title": "Ortofoto 2021 Veneto"}]
    assert best_matching_layer("Ortofoto del Veneto 2021", layers) == "rv:orto"
    assert best_matching_layer("Niente in comune", layers) is None


@respx.mock
def test_list_layers_wmts_with_cors_gives_geolibre_url():
    respx.get(f"{AGEA22_WMTS}?SERVICE=WMTS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, content=(FIXTURES / "wmts_caps_agea2022.xml").read_bytes())
    )
    tile = respx.get(url__startswith=f"{AGEA22_WMTS}/tile/").mock(
        return_value=httpx.Response(200, content=b"jpg", headers={"Access-Control-Allow-Origin": "https://web.geolibre.app"})
    )
    rows = list_layers(AGEA22_ID, [{"type": "WMTS", "url": f"{AGEA22_WMTS}?", "source": "resources_nst"}], timeout=1)
    assert tile.calls.last.request.headers["Origin"] == "https://web.geolibre.app"
    assert rows == [
        {
            "service": AGEA22_WMTS,
            "kind": "wmts",
            "name": "AgEA_Ortofoto_AgEA_2022",
            "title": "AgEA_Ortofoto_AgEA_2022",
            "crs": "EPSG:3857",
            "tile_url": AGEA22_TEMPLATE,
            "cors": True,
            "geolibre_url": "https://web.geolibre.app/?plugin=openrndt-geolibre"
            "&rndt=agea%3AOI%3ADATEVOLO%3Am001%2B-%2B%2B-%2B2026-09-25%2B12%3A42%3A55"
            "&rndtLayer=agea%3AOI%3ADATEVOLO%3Am001%2B-%2B%2B-%2B2026-09-25%2B12%3A42%3A55~wmts~AgEA_Ortofoto_AgEA_2022",
            "note": None,
            "error": None,
            "getmap": None,
            "getmap_error": None,
        }
    ]


@respx.mock
def test_list_layers_wmts_without_cors_no_link():
    respx.get(f"{AGEA22_WMTS}?SERVICE=WMTS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, content=(FIXTURES / "wmts_caps_agea2022.xml").read_bytes())
    )
    respx.get(url__startswith=f"{AGEA22_WMTS}/tile/").mock(return_value=httpx.Response(200, content=b"jpg"))
    row = list_layers(AGEA22_ID, [{"type": "WMTS", "url": f"{AGEA22_WMTS}?", "source": "links_s"}], timeout=1)[0]
    assert row["cors"] is False and row["geolibre_url"] is None
    assert "CORS" in row["note"]


@respx.mock
def test_list_layers_wmts_upgrades_declared_http_and_skips_national():
    """Veneto: GetTile dichiarato in http, capabilities lette in https → tile in https; il layer solo EPSG:3003 ha la nota."""
    base = "https://idt2.regione.veneto.it/gwc/service/wmts"
    respx.get(f"{base}?SERVICE=WMTS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, content=(FIXTURES / "wmts_caps_veneto_gwc.xml").read_bytes())
    )
    tile = respx.get(url__startswith=f"{base}?SERVICE=WMTS&REQUEST=GetTile").mock(
        return_value=httpx.Response(200, content=b"png", headers={"Access-Control-Allow-Origin": "*"})
    )
    gm, national = list_layers("r_veneto:x", [{"type": "WMTS", "url": base, "source": "links_s"}], timeout=1)
    assert tile.called
    assert gm["tile_url"].startswith("https://") and gm["geolibre_url"].endswith("~wmts~rv%3Actr_128_bicubic")
    assert national["geolibre_url"] is None and "EPSG:3003" in national["note"]


@respx.mock
def test_list_layers_wmts_tile_error_no_link():
    respx.get(f"{AGEA22_WMTS}?SERVICE=WMTS&REQUEST=GetCapabilities").mock(
        return_value=httpx.Response(200, content=(FIXTURES / "wmts_caps_agea2022.xml").read_bytes())
    )
    respx.get(url__startswith=f"{AGEA22_WMTS}/tile/").mock(return_value=httpx.Response(404))
    row = list_layers(AGEA22_ID, [{"type": "WMTS", "url": f"{AGEA22_WMTS}?", "source": "links_s"}], timeout=1)[0]
    assert row["cors"] is None and row["geolibre_url"] is None
    assert "tile HTTP 404" in row["note"]



def _row(kind, name, crs="EPSG:3857", service="https://s.it/wms", url="x"):
    return {"kind": kind, "name": name, "title": name, "crs": crs, "service": service, "geolibre_url": url}


def test_pick_map_layer_rules():
    from openrndt.resources import pick_map_layer

    rows = [
        _row("wms", "a:strade"),
        _row("wms", "a:fiumi"),
        _row("wms", "a:http", service="http://s.it/wms"),
        _row("wms", "a:utm", crs="EPSG:32632"),
        _row("wms", "a:none", url=None),
    ]
    getmap = [{"type": "WMS", "url": "https://s.it/wms?REQUEST=GetMap&LAYERS=a:fiumi"}]
    assert pick_map_layer(rows, getmap)["name"] == "a:fiumi"
    assert pick_map_layer(rows, [], title="Rete dei fiumi")["name"] == "a:fiumi"
    assert pick_map_layer(rows, [], title="Niente") is None
    assert pick_map_layer(rows, [], title="Rete dei fiumi", record_type="service") is None
    assert pick_map_layer(rows[2:], [], title="x") is None
    assert pick_map_layer([_row("wmts", "o", crs="EPSG:3857")], [])["name"] == "o"



def test_web_mercator_zooms_rejects_nan_scale():
    """`ScaleDenominator` "NaN" passa `float()`: la griglia non è usabile, niente eccezione."""
    caps = _wmts("wmts_caps_agea2022.xml")
    caps["sets"]["GoogleMapsCompatible"]["matrices"][0]["scale"] = float("nan")
    assert web_mercator_zooms(caps["sets"]["GoogleMapsCompatible"]) is None
    assert plan_wmts_layer(caps, caps["layers"][0])["ok"] is True  # resta default028mm


@respx.mock
def test_list_layers_wmts_nan_everywhere_no_crash():
    xml = (FIXTURES / "wmts_caps_agea2022.xml").read_text(encoding="utf-8")
    import re

    xml = re.sub(r"<ScaleDenominator>[^<]*</ScaleDenominator>", "<ScaleDenominator>NaN</ScaleDenominator>", xml)
    respx.get(f"{AGEA22_WMTS}?SERVICE=WMTS&REQUEST=GetCapabilities").mock(return_value=httpx.Response(200, text=xml))
    row = list_layers(AGEA22_ID, [{"type": "WMTS", "url": f"{AGEA22_WMTS}?", "source": "links_s"}], timeout=1)[0]
    assert row["geolibre_url"] is None and "Web Mercator" in row["note"]


@respx.mock
def test_tile_cors_follows_redirect_and_reads_final_response():
    from openrndt.resources import tile_cors

    respx.get("https://a.test/tile/1/2/3").mock(
        return_value=httpx.Response(302, headers={"location": "https://b.test/t.png", "Access-Control-Allow-Origin": "*"})
    )
    respx.get("https://b.test/t.png").mock(return_value=httpx.Response(200, content=b"png"))
    assert tile_cors("https://a.test/tile/1/2/3", 1) == (False, None)


def test_tile_cors_blocks_redirect_to_private_host():
    from openrndt.resources import tile_cors

    with respx.mock:
        respx.get("https://a.test/tile").mock(return_value=httpx.Response(302, headers={"location": "http://10.0.0.1/t"}))
        cors, error = tile_cors("https://a.test/tile", 1)
    assert cors is None and error.startswith("url-blocked:")


# --- GetMap di controllo per layer (issue #31) --------------------------------

from urllib.parse import parse_qs, urlparse  # noqa: E402

from openrndt.resources import (  # noqa: E402
    check_scale,
    probe_wms_layer,
    wms_getmap_check_url,
)

PCN = "http://wms.pcn.minambiente.it/ogc?map=/ms_ogc/WMS_v1.3/raster/ortofoto_colore_alluvione_messina.map"
PCN_CAPS = f"{PCN}&SERVICE=WMS&REQUEST=GetCapabilities"
ORTO = "OI.ORTOIMMAGINICOLORE.ALLUVIONE.MESSINA.33"
DATEVOLO = "OI.DATEVOLO.ALLUVIONE.MESSINA.33"
SHP_ERROR = (
    '<?xml version="1.0"?><ServiceExceptionReport version="1.3.0"><ServiceException>'
    "msShapefileOpen(): Unable to access file.</ServiceException></ServiceExceptionReport>"
)


def _query(url: str) -> dict[str, str]:
    return {k.upper(): v[0] for k, v in parse_qs(urlparse(url).query, keep_blank_values=True).items()}


def test_parse_wms_capabilities_reads_scale_limits():
    orto, datevolo = parse_wms_capabilities(_caps("wms_caps_pcn_messina.xml"))["layers"]
    assert (orto["min_scale"], orto["max_scale"]) == (None, 100000.0)
    assert (datevolo["min_scale"], datevolo["max_scale"]) == (None, None)


def test_parse_wms_capabilities_scale_hint_111_is_inherited():
    xml = WMS_111.replace('<Layer><Name>gruppo</Name>', '<Layer><Name>gruppo</Name><ScaleHint min="0" max="28"/>')
    gruppo, foglia = parse_wms_capabilities(xml)["layers"]
    # diagonale del pixel di 28 m: 28 / (sqrt(2) * 0,00028) = 1:70.711
    assert gruppo["min_scale"] is None and round(gruppo["max_scale"]) == 70711
    assert foglia["max_scale"] == gruppo["max_scale"]


@pytest.mark.parametrize(
    ("lo", "hi", "expected"),
    [(None, None, 25000.0), (None, 100000.0, 50000.0), (1000.0, None, 2000.0), (1000.0, 100000.0, 10000.0)],
)
def test_check_scale_stays_inside_limits(lo, hi, expected):
    assert check_scale(lo, hi) == pytest.approx(expected)


def test_wms_getmap_check_url_messina_is_inside_max_scale():
    orto = parse_wms_capabilities(_caps("wms_caps_pcn_messina.xml"))["layers"][0]
    q = _query(wms_getmap_check_url(PCN, "1.3.0", orto))
    assert (q["MAP"], q["REQUEST"], q["LAYERS"], q["CRS"], q["WIDTH"]) == (
        "/ms_ogc/WMS_v1.3/raster/ortofoto_colore_alluvione_messina.map", "GetMap", ORTO, "EPSG:3857", "64"
    )
    x0, _, x1, _ = map(float, q["BBOX"].split(","))
    # 1:50.000 su 64 px: 896 m, sotto il limite di 1:100.000 del layer
    assert x1 - x0 == pytest.approx(50000 * 0.00028 * 64)


@pytest.mark.parametrize(("crs", "lat_first"), [("EPSG:4326", True), ("CRS:84", False)])
def test_wms_getmap_check_url_geographic_axis_order(crs, lat_first):
    layer = {"name": "x", "crs": [crs], "bbox": [12.0, 40.0, 14.0, 42.0], "min_scale": None, "max_scale": None}
    q = _query(wms_getmap_check_url("https://g.test/wms", "1.3.0", layer))
    assert q["CRS"] == crs
    a0, b0, _, _ = map(float, q["BBOX"].split(","))
    assert (a0 < 41.0 < a0 + 1 and b0 < 13.0 < b0 + 1) if lat_first else (a0 < 13.0 and b0 < 41.0 < b0 + 1)


def test_wms_getmap_check_url_projected_only_asks_3857():
    layer = {"name": "x", "crs": ["EPSG:25833"], "bbox": None, "min_scale": None, "max_scale": None}
    assert _query(wms_getmap_check_url("https://g.test/wms", "1.1.1", layer))["SRS"] == "EPSG:3857"


GM = "https://g.test/wms?REQUEST=GetMap"


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        (httpx.Response(200, content=_png(64, 64)), ("ok", None)),
        (httpx.Response(200, content=b"\xff\xd8\xff"), ("ok", None)),
        (httpx.Response(200, text=SHP_ERROR), ("server-error", "msShapefileOpen(): Unable to access file.")),
        (
            httpx.Response(200, text='<ServiceExceptionReport><ServiceException code="InvalidCRS">no</ServiceException></ServiceExceptionReport>'),
            (None, "richiesta di prova rifiutata: no"),
        ),
        (httpx.Response(500), ("server-error", "HTTP 500")),
        (
            httpx.Response(200, text="<html>login</html>", headers={"Content-Type": "text/html; charset=utf-8"}),
            ("server-error", "la risposta non è un'immagine (text/html)"),
        ),
        (
            httpx.Response(200, content=b"", headers={"Content-Type": "application/octet-stream"}),
            ("server-error", "risposta vuota (application/octet-stream)"),
        ),
    ],
)
@respx.mock
def test_probe_wms_layer_outcomes(response, expected):
    respx.get(GM).mock(return_value=response)
    assert probe_wms_layer(GM, timeout=1) == expected


@respx.mock
def test_probe_wms_layer_timeout_is_no_response():
    respx.get(GM).mock(side_effect=httpx.ReadTimeout("slow"))
    assert probe_wms_layer(GM, timeout=1) == ("no-response", "ReadTimeout")


def _pcn_mocks() -> dict[str, respx.Route]:
    respx.get(PCN_CAPS).mock(return_value=httpx.Response(200, text=_caps("wms_caps_pcn_messina.xml")))
    return {
        ORTO: respx.get(url__regex=rf".*REQUEST=GetMap.*LAYERS={ORTO}").mock(return_value=httpx.Response(200, text=SHP_ERROR)),
        DATEVOLO: respx.get(url__regex=rf".*REQUEST=GetMap.*LAYERS={DATEVOLO}").mock(
            return_value=httpx.Response(200, content=_png(64, 64))
        ),
    }


PCN_RESOURCES = [{"type": "WMS", "url": f"{PCN}&service=wms&request=getCapabilities&version=1.3.0", "source": "links_s"}]


@respx.mock
def test_list_layers_probe_record_service_tries_every_layer():
    # Scheda di servizio «Ortofoto a colori…»: per titolo vincerebbe DATEVOLO (6 parole contro 3)
    routes = _pcn_mocks()
    rows = list_layers(
        "m_amte:s", PCN_RESOURCES, timeout=1, title="Ortofoto a colori alluvione Messina - Ottobre 2009",
        probe="record", record_type="service",
    )
    assert [(r["name"], r["getmap"]) for r in rows] == [(ORTO, "server-error"), (DATEVOLO, "ok")]
    assert rows[0]["getmap_error"] == "msShapefileOpen(): Unable to access file."
    assert routes[ORTO].call_count == routes[DATEVOLO].call_count == 1


@respx.mock
def test_list_layers_probe_record_dataset_tries_its_layer_only():
    routes = _pcn_mocks()
    rows = list_layers(
        "m_amte:d", PCN_RESOURCES, timeout=1, title="Date ortofoto a colori alluvione Messina - Ottobre 2009",
        probe="record", record_type="dataset",
    )
    assert [(r["name"], r["getmap"], r["getmap_error"]) for r in rows] == [(ORTO, None, None), (DATEVOLO, "ok", None)]
    assert not routes[ORTO].called


@respx.mock
def test_list_layers_probe_record_follows_layer_named_in_url():
    routes = _pcn_mocks()
    resources = [{"type": "WMS", "url": f"{PCN}&LAYERS={ORTO}", "source": "links_s"}]
    rows = list_layers("m_amte:d", resources, timeout=1, title="Date ortofoto", probe="record", record_type="dataset")
    assert [r["getmap"] for r in rows] == ["server-error", None]
    assert not routes[DATEVOLO].called


@respx.mock
def test_list_layers_probe_record_without_match_says_why():
    routes = _pcn_mocks()
    rows = list_layers("m_amte:d", PCN_RESOURCES, timeout=1, title="Rete idrografica", probe="record")
    assert {r["getmap_error"] for r in rows} == {"non provato: nessun layer del servizio corrisponde alla scheda"}
    assert not routes[ORTO].called and not routes[DATEVOLO].called


@respx.mock
def test_list_layers_probe_all_and_none():
    routes = _pcn_mocks()
    rows = list_layers("m_amte:d", PCN_RESOURCES, timeout=1, title="Rete idrografica", probe="all")
    assert [r["getmap"] for r in rows] == ["server-error", "ok"]
    rows = list_layers("m_amte:d", PCN_RESOURCES, timeout=1, title="Rete idrografica")
    assert [r["getmap"] for r in rows] == [None, None]
    assert routes[ORTO].call_count == 1
    with pytest.raises(ValueError, match="probe non valido"):
        list_layers("m_amte:d", PCN_RESOURCES, timeout=1, probe="tutti")


@respx.mock
def test_list_layers_probe_limit_skips_service_and_counts():
    routes = _pcn_mocks()
    kwargs = {"timeout": 1, "title": "Ortofoto", "record_type": "service"}
    rows = list_layers("m_amte:s", PCN_RESOURCES, probe="record", probe_limit=1, **kwargs)
    assert {(r["getmap"], r["getmap_error"]) for r in rows} == {(None, "non provato: 2 layer da provare, più di 1")}
    assert not routes[ORTO].called and not routes[DATEVOLO].called
    rows = list_layers("m_amte:s", PCN_RESOURCES, probe="record", probe_limit=2, **kwargs)
    assert [r["getmap"] for r in rows] == ["server-error", "ok"]


# --- ArcGIS REST (issue #33) --------------------------------------------------

from openrndt.resources import (  # noqa: E402
    arcgis_check_url,
    geolibre_map_url,
    parse_arcgis_service,
    parse_arcgis_url,
)

AG = "https://ag.test/arcgis/rest/services/gpt/alberi/MapServer"
UTM = {"xmin": 466582.0, "ymin": 4966874.0, "xmax": 668818.0, "ymax": 5156188.0, "spatialReference": {"wkid": 32632}}


def _ag_info(*layers, capabilities="Map,Query,Data", **extra):
    return {
        "capabilities": capabilities,
        "fullExtent": UTM,
        "layers": [{"id": i, "name": n, "subLayerIds": None, "minScale": 0, "maxScale": 0} for i, n in layers],
        **extra,
    }


def _ag_mock(base: str, info, *, cors=True, image=None) -> respx.Route:
    headers = CORS if cors else {}
    respx.get(f"{base}?f=json").mock(return_value=httpx.Response(200, json=info, headers=headers))
    return respx.get(url__startswith=f"{base}/export").mock(
        return_value=image or httpx.Response(200, content=_png(64, 64), headers=headers)
    )


def _ag_resources(*urls):
    return [{"type": "MapServer", "url": u, "source": "links"} for u in urls]


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (AG, (AG, "MapServer", None)),
        (f"{AG}/3/", (AG, "MapServer", "3")),
        ("http://a.it/x/rest/services/y/imageserver?f=json", ("http://a.it/x/rest/services/y/ImageServer", "ImageServer", None)),
        (f"{AG}/WMSServer?request=GetCapabilities", None),
        (f"{AG}/WMTS", None),
        (f"{AG}?SERVICE=WMTS&REQUEST=GetCapabilities", None),
        (f"{AG}?service=wms", None),
        ("https://a.it/arcgis/services/y/MapServer", None),
    ],
)
def test_parse_arcgis_url(url, expected):
    parsed = parse_arcgis_url(url)
    assert (parsed and (parsed["service"], parsed["type"], parsed["layer"])) == expected


def test_parse_arcgis_service_leaves_and_reversed_scales():
    info = _ag_info((1, "Foglia"))
    info["layers"][0].update(minScale=100000, maxScale=1000)
    info["layers"] += [{"id": 0, "name": "Gruppo", "subLayerIds": [1]}, {"id": 2, "name": "Vuoto", "type": "Group Layer"}]
    service = parse_arcgis_service(info, "MapServer")
    (layer,) = service["layers"]
    # minScale di ArcGIS è la scala più lontana: nei WMS è il massimo
    assert (layer["name"], layer["min_scale"], layer["max_scale"]) == ("1", 1000.0, 100000.0)
    assert service["draws"] and service["wkid"] == 32632


@pytest.mark.parametrize(
    ("kind", "capabilities", "draws"),
    [
        ("MapServer", "Map,Query", True),
        ("MapServer", "", True),
        ("MapServer", "Query", False),
        ("ImageServer", "Image,Metadata", True),
        ("FeatureServer", "Query", False),
        ("FeatureServer", "", False),
    ],
)
def test_parse_arcgis_service_draws(kind, capabilities, draws):
    assert parse_arcgis_service(_ag_info((0, "x"), capabilities=capabilities), kind)["draws"] is draws


def test_parse_arcgis_service_image_server_is_layer_zero():
    info = {"name": "rischi/connettivita", "capabilities": "Image", "fullExtent": {"xmin": "NaN"}}
    service = parse_arcgis_service(info, "ImageServer")
    assert [(layer["name"], layer["title"]) for layer in service["layers"]] == [("0", "connettivita")]
    assert service["extent"] is None and service["wkid"] is None


def test_parse_arcgis_service_error_in_http_200():
    with pytest.raises(ValueError, match="errore ArcGIS 499: Token Required .*accesso"):
        parse_arcgis_service({"error": {"code": 499, "message": "Token Required"}}, "MapServer")


def test_arcgis_check_url_keeps_service_crs_and_scale():
    info = _ag_info((4, "x"))
    info["layers"][0]["minScale"] = 100000
    service = parse_arcgis_service(info, "MapServer")
    url = arcgis_check_url(AG, service, service["layers"][0])
    q = _query(url)
    assert url.startswith(f"{AG}/export?")
    assert (q["BBOXSR"], q["IMAGESR"], q["LAYERS"], q["SIZE"], q["F"]) == ("32632", "3857", "show:4", "64,64", "image")
    x0, y0, x1, y1 = map(float, q["BBOX"].split(","))
    assert x1 - x0 == pytest.approx(50000 * 0.00028 * 64) and (x0 + x1) / 2 == pytest.approx(567700)

    image = {**service, "extent": [12.0, 42.0, 13.0, 43.0], "wkid": 4326}
    q = _query(arcgis_check_url("https://a.it/rest/services/y/ImageServer", image, service["layers"][0]))
    assert "LAYERS" not in q and float(q["BBOX"].split(",")[2]) < 12.51


@respx.mock
def test_list_layers_arcgis_links_and_probe():
    _ag_mock(AG, _ag_info((0, "Alberi monumentali"), (3, "Filari")))
    rows = list_layers("r:1", _ag_resources(AG, f"{AG}/3"), timeout=1, title="Filari", probe="record")
    assert [(r["kind"], r["name"], r["crs"], r["cors"], r["getmap"]) for r in rows] == [
        ("arcgis", "0", "EPSG:3857", True, None),
        ("arcgis", "3", "EPSG:3857", True, "ok"),
    ]
    assert rows[1]["geolibre_url"].endswith("rndtLayer=r%3A1~arcgis~3")


@respx.mock
def test_list_layers_arcgis_same_id_in_two_services_gives_no_link():
    other = AG.replace("alberi", "boschi")
    _ag_mock(AG, _ag_info((0, "Alberi"), (1, "Filari")))
    _ag_mock(other, _ag_info((0, "Boschi")))
    features = AG.replace("MapServer", "FeatureServer")
    _ag_mock(features, _ag_info((1, "Filari"), capabilities="Query"))
    rows = list_layers("r:1", _ag_resources(AG, other, features), timeout=1)
    assert [bool(r["geolibre_url"]) for r in rows] == [False, True, False, False]
    assert "stesso id" in rows[0]["note"] and "stesso id" in rows[2]["note"]
    assert "elementi" in rows[3]["note"]


@respx.mock
def test_list_layers_arcgis_without_cors_or_image_gives_no_link():
    _ag_mock(AG, _ag_info((0, "x")), cors=False)
    (row,) = list_layers("r:1", _ag_resources(AG), timeout=1)
    assert row["geolibre_url"] is None and "CORS" in row["note"]

    broken = httpx.Response(200, json={"error": {"code": 400, "message": "Unable to draw"}}, headers=CORS)
    _ag_mock(AG, _ag_info((0, "x")), image=broken)
    (row,) = list_layers("r:1", _ag_resources(AG), timeout=1, probe="all")
    assert row["geolibre_url"] is None and "immagine di prova" in row["note"]
    assert (row["getmap"], row["getmap_error"]) == ("server-error", "errore ArcGIS 400: Unable to draw")


@respx.mock
def test_list_layers_arcgis_tries_https_first():
    _ag_mock(AG, _ag_info((0, "x")))
    (row,) = list_layers("r:1", _ag_resources(AG.replace("https", "http")), timeout=1)
    assert row["service"] == AG and row["geolibre_url"]


@respx.mock
def test_list_layers_arcgis_not_json_is_an_error_row():
    respx.get(f"{AG}?f=json").mock(return_value=httpx.Response(200, text="<html>"))
    (row,) = list_layers("r:1", _ag_resources(AG), timeout=1)
    assert row["name"] is None and row["error"] == "Il servizio non ha restituito JSON."


@respx.mock
def test_geolibre_map_url_arcgis_only_when_nothing_else():
    payload = {"_id": "r:1", "_source": {"title": "Alberi", "links_s": []}, "links": [{"dctype": "MapServer", "href": AG}]}
    assert extract_resources(payload)
    _ag_mock(AG, _ag_info((0, "Alberi")))
    assert geolibre_map_url(payload, timeout=1).endswith("~arcgis~0")


@respx.mock
def test_geolibre_map_url_prefers_wms_and_does_not_read_arcgis():
    wms = "https://w.test/wms"
    respx.get(url__regex=r"https://w\.test/wms\?.*GetCapabilities").mock(
        return_value=httpx.Response(200, text=_caps("wms_caps_agea2020_rgb.xml"), headers=CORS)
    )
    arcgis = respx.get(url__startswith=AG).mock(return_value=httpx.Response(200, json=_ag_info((0, "x")), headers=CORS))
    respx.get(url__regex=r"https://w\.test/wms\?.*GetMap").mock(return_value=httpx.Response(200, content=_png(64, 64), headers=CORS))
    payload = {
        "_id": "r:1",
        "_source": {"title": "AGEA"},
        "links": [{"dctype": "MapServer", "href": AG}, {"dctype": "WMS", "href": f"{wms}?service=WMS&request=GetCapabilities"}],
    }
    assert "~wms~" in geolibre_map_url(payload, timeout=1)
    assert not arcgis.called


@respx.mock
def test_geolibre_map_url_keeps_wmts_on_mapserver_address():
    # `…/MapServer?SERVICE=WMTS` è un WMTS: resta fra i candidati anche con un WMS nella scheda
    from unittest.mock import patch

    payload = {
        "_id": "r:1",
        "_source": {"title": "AGEA"},
        "links": [{"dctype": "WMS", "href": "https://w.test/wms"}, {"dctype": "WMTS", "href": f"{AG}?SERVICE=WMTS"}],
    }
    with patch("openrndt.resources.list_layers", return_value=[]) as listed:
        geolibre_map_url(payload, timeout=1)
    assert [r["type"] for r in listed.call_args_list[0].args[1]] == ["WMS", "WMTS"]


def test_pick_map_layer_arcgis_layer_named_by_its_own_url():
    from openrndt.resources import pick_map_layer

    def row(service, name):
        return {"kind": "arcgis", "service": service, "name": name, "title": "x", "crs": "EPSG:3857", "geolibre_url": name}

    other = AG.replace("alberi", "boschi")
    rows = [row(other, "3"), row(AG, "2"), row(AG, "1")]
    assert pick_map_layer(rows, _ag_resources(other, f"{AG}/2"), title="")["name"] == "2"
    wms = {**row("https://w.test/wms", "a"), "kind": "wms"}
    assert pick_map_layer([wms, *rows], _ag_resources(f"{AG}/2"), title="") is wms
