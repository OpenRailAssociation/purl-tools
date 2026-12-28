# SPDX-FileCopyrightText: 2025 DB Systel GmbH
#
# SPDX-License-Identifier: Apache-2.0

"""Test purl2clearlydefined()."""

import pytest

from purltools import purl2clearlydefined


def test_purl2cd_empty_version(caplog) -> None:
    """App shall fail when no version in purl given."""
    purl = "pkg:cocoapods/AFNetworking"
    with pytest.raises(SystemExit):
        purl2clearlydefined(purl)
    assert "Version is None. This is required" in caplog.text


def test_purl2cd_empty_version_with_quali(caplog) -> None:
    """App shall fail when no version in purl given, even if qualifier given."""
    purl = "pkg:deb/debian/mini-httpd@?arch=arm64&distro=buster"
    with pytest.raises(SystemExit):
        purl2clearlydefined(purl)
    assert "Version is None. This is required" in caplog.text


def test_purl2cd_cocoapods() -> None:
    """CocoaPods packages."""
    purl = "pkg:cocoapods/AFNetworking@4.0.1"
    expected_coordinates = "pod/cocoapods/-/AFNetworking/4.0.1"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_cargo() -> None:
    """Cargo (crates.io) packages."""
    purl = "pkg:cargo/bitflags@1.0.4"
    expected_coordinates = "crate/cratesio/-/bitflags/1.0.4"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_composer() -> None:
    """Composer (PHP) packages."""
    purl = "pkg:composer/symfony/polyfill-mbstring@v1.11.0"
    expected_coordinates = "composer/packagist/symfony/polyfill-mbstring/v1.11.0"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_conda() -> None:
    """Conda packages."""
    purl = "pkg:conda/absl-py@0.4.1?build=py36h06a4308_0&channel=main&subdir=linux-64&type=tar.bz2"
    expected_coordinates = "conda/anaconda-main/linux-64/absl-py/0.4.1-py36h06a4308_0"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_deb() -> None:
    """Debian packages."""
    purl = "pkg:deb/debian/mini-httpd@1.30-0.2?arch=arm64&distro=buster"
    expected_coordinates = "deb/debian/-/mini-httpd/1.30-0.2_arm64"

    assert purl2clearlydefined(purl) == expected_coordinates

    purl = "pkg:deb/debian/mini-httpd@1.30-0.2?arch=source"
    expected_coordinates = "debsrc/debian/-/mini-httpd/1.30-0.2"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_gem() -> None:
    """Gem (Ruby) packages."""
    purl = "pkg:gem/sorbet@0.5.11798"
    expected_coordinates = "gem/rubygems/-/sorbet/0.5.11798"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_github_commit() -> None:
    """GitHub PURLs using commit."""
    purl = (
        "pkg:github/openrailassociation/github-org-manager@cecadcd39d4d741daa21551beb8f2855cf6b1dc6"
    )
    expected_coordinates = (
        "git/github/openrailassociation/github-org-manager/cecadcd39d4d741daa21551beb8f2855cf6b1dc6"
    )

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_github_tag() -> None:
    """GitHub PURLs using a tag."""
    purl = "pkg:github/openrailassociation/github-org-manager@v0.5.7"
    expected_coordinates = (
        "git/github/openrailassociation/github-org-manager/1004ad1ac52465b97602a93d25d3ea1713d4b5d8"
    )

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_pypi() -> None:
    """PyPI packages."""
    purl = "pkg:pypi/backports.ssl-match-hostname@3.7.0.1"
    expected_coordinates = "pypi/pypi/-/backports.ssl-match-hostname/3.7.0.1"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_npm_normal() -> None:
    """NPM packages without group."""
    purl = "pkg:npm/ansi-styles@6.2.1"
    expected_coordinates = "npm/npmjs/-/ansi-styles/6.2.1"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_npm_group() -> None:
    """NPM packages with group."""
    purl = "pkg:npm/@vitest/utils@3.0.5"
    expected_coordinates = "npm/npmjs/@vitest/utils/3.0.5"

    assert purl2clearlydefined(purl) == expected_coordinates


def test_purl2cd_npm_group_url_encoded() -> None:
    """NPM packages with group, @ URL-encoded."""
    purl = "pkg:npm/%40vitest/utils@3.0.5"
    expected_coordinates = "npm/npmjs/@vitest/utils/3.0.5"

    assert purl2clearlydefined(purl) == expected_coordinates


@pytest.mark.parametrize(
    ("purl", "expected"),
    [
        ("pkg:golang/github.com/acme/lib@1.2.3", "go/golang/github.com%2facme/lib/v1.2.3"),
        ("pkg:maven/org.example/lib@1.2", "maven/mavencentral/org.example/lib/1.2"),
        ("pkg:maven/androidx.core/core@1.2", "maven/mavengoogle/androidx.core/core/1.2"),
        ("pkg:maven/org.example/GradlePlugin@1", "maven/gradleplugin/org.example/GradlePlugin/1"),
        ("pkg:nuget/Example@1.0", "nuget/nuget/-/Example/1.0"),
        ("pkg:deb/debian/foo@1.0", "deb/debian/-/foo/1.0"),
        (
            "pkg:conda/foo@1?channel=conda-forge&subdir=noarch",
            "conda/conda-forge/noarch/foo/1",
        ),
        ("pkg:conda/foo@1?channel=anaconda-r&subdir=noarch", "conda/anaconda-r/noarch/foo/1"),
    ],
)
def test_additional_coordinates(purl: str, expected: str) -> None:
    """Cover additional package types, providers and optional qualifiers."""
    assert purl2clearlydefined(purl) == expected


@pytest.mark.parametrize("host", ["gitlab", "bitbucket"])
def test_git_host_commit(host: str) -> None:
    """Keep the Git provider and revision without resolving a tag."""
    revision = "a" * 40
    assert (
        purl2clearlydefined(f"pkg:{host}/acme/lib@{revision}") == f"git/{host}/acme/lib/{revision}"
    )


@pytest.mark.parametrize(
    ("purl", "message"),
    [
        ("invalid", "Failed to parse purl"),
        ("pkg:generic/example@1", "Unsupported package type: generic"),
    ],
)
def test_invalid_input(purl: str, message: str) -> None:
    """Report invalid syntax separately from unsupported package types."""
    with pytest.raises(ValueError, match=message):
        purl2clearlydefined(purl)
