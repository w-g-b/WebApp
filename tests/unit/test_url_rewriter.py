import pytest
from src.services.url_rewriter import UrlRewriter
from src.models.resource_reference import ResourceReference, ResourceType


@pytest.fixture
def url_rewriter():
    return UrlRewriter()


def test_get_resource_type_images(url_rewriter):
    assert (
        url_rewriter.get_resource_type("https://example.com/image.png")
        == ResourceType.IMAGE
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/image.jpg")
        == ResourceType.IMAGE
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/image.jpeg")
        == ResourceType.IMAGE
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/image.gif")
        == ResourceType.IMAGE
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/image.svg")
        == ResourceType.IMAGE
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/image.ico")
        == ResourceType.IMAGE
    )


def test_get_resource_type_stylesheets(url_rewriter):
    assert (
        url_rewriter.get_resource_type("https://example.com/style.css")
        == ResourceType.STYLESHEET
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/stylesheet.css")
        == ResourceType.STYLESHEET
    )


def test_get_resource_type_scripts(url_rewriter):
    assert (
        url_rewriter.get_resource_type("https://example.com/script.js")
        == ResourceType.SCRIPT
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/app.mjs")
        == ResourceType.SCRIPT
    )


def test_get_resource_type_fonts(url_rewriter):
    assert (
        url_rewriter.get_resource_type("https://example.com/font.woff")
        == ResourceType.FONT
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/font.woff2")
        == ResourceType.FONT
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/font.ttf")
        == ResourceType.FONT
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/font.otf")
        == ResourceType.FONT
    )


def test_get_resource_type_data_url(url_rewriter):
    assert (
        url_rewriter.get_resource_type("data:image/png;base64,abc==")
        == ResourceType.OTHER
    )


def test_get_resource_type_other(url_rewriter):
    assert (
        url_rewriter.get_resource_type("https://example.com/file.pdf")
        == ResourceType.OTHER
    )
    assert (
        url_rewriter.get_resource_type("https://example.com/video.mp4")
        == ResourceType.OTHER
    )


def test_extract_references_images(url_rewriter):
    html = '<html><body><img src="https://example.com/image.png"></body></html>'
    refs = url_rewriter.extract_references(html, "https://example.com")

    assert len(refs) == 1
    assert refs[0].original_url == "https://example.com/image.png"
    assert refs[0].resource_type == ResourceType.IMAGE
    assert refs[0].base_url == "https://example.com"


def test_extract_references_multiple_resource_types(url_rewriter):
    html = """<html>
        <body>
            <img src="https://example.com/image.png">
            <link rel="stylesheet" href="https://example.com/style.css">
            <script src="https://example.com/script.js"></script>
            <link rel="icon" href="https://example.com/icon.ico">
        </body>
    </html>"""
    refs = url_rewriter.extract_references(html, "https://example.com")

    assert len(refs) == 4
    assert refs[0].resource_type == ResourceType.IMAGE
    assert refs[1].resource_type == ResourceType.STYLESHEET
    assert refs[2].resource_type == ResourceType.SCRIPT
    assert refs[3].resource_type == ResourceType.IMAGE


def test_extract_references_data_urls(url_rewriter):
    html = '<html><body><img src="data:image/png;base64,abc=="></body></html>'
    refs = url_rewriter.extract_references(html, "https://example.com")

    assert len(refs) == 0


def test_extract_references_source_tags(url_rewriter):
    html = '<html><body><video><source src="https://example.com/video.mp4"></source></video></body></html>'
    refs = url_rewriter.extract_references(html, "https://example.com")

    assert len(refs) == 1
    assert refs[0].original_url == "https://example.com/video.mp4"


def test_rewrite_url_data_url(url_rewriter):
    result = url_rewriter.rewrite_url(
        "data:image/png;base64,abc==", "https://example.com"
    )
    assert result == "data:image/png;base64,abc=="


def test_rewrite_url_anchor_link(url_rewriter):
    result = url_rewriter.rewrite_url(
        "https://example.com#section", "https://example.com"
    )
    assert result == "/proxy/https://example.com#section"


def test_rewrite_url_with_anchor(url_rewriter):
    result = url_rewriter.rewrite_url(
        "https://example.com/page#section", "https://example.com"
    )
    assert result == "/proxy/https://example.com/page#section"


def test_rewrite_url_without_anchor(url_rewriter):
    result = url_rewriter.rewrite_url(
        "https://example.com/image.png", "https://example.com"
    )
    assert result.startswith("/proxy/")
    assert "https://example.com" in result


def test_rewrite_url_relative(url_rewriter):
    result = url_rewriter.rewrite_url("/images/test.png", "https://example.com/page/")
    assert result.startswith("/proxy/")
    assert "https://example.com" in result


def test_rewrite_url_absolute(url_rewriter):
    result = url_rewriter.rewrite_url(
        "https://another.com/image.png", "https://example.com/"
    )
    assert result == "/proxy/https://another.com/image.png"
