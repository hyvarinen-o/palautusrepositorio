*** Settings ***
Documentation       Kivi-paperi-sakset-sovelluksen olennaiset Chromium-selainpolut.
Library             SeleniumLibrary
Library             Process
Suite Setup         Käynnistä sovellus
Suite Teardown      Sulje sovellus
Test Setup          Avaa uusi pelisivu
Test Teardown       Close All Browsers

*** Variables ***
${BASE_URL}         http://127.0.0.1:8000
${PROJECT_ROOT}     ${CURDIR}/../..

*** Test Cases ***
Aloitus näyttää pelin ja nollapisteet
    Title Should Be    Kivi, paperi, sakset
    Element Should Contain    css:h1    Kivi. Paperi.
    Element Text Should Be    css:#player-score    0
    Element Text Should Be    css:#opponent-score    0
    Element Text Should Be    css:#draw-score    0 TASAPELIÄ

Helppo tekoäly pelaa ja pisteet päivittyvät
    Click Element    css:button[data-move="k"]
    Wait Until Element Contains    css:#opponent-score    1
    Element Should Contain    css:.round-result    Tietokone voitti kierroksen!
    Element Should Contain    css:.round-result    Kivi vastaan Paperi.

Muistava tekoäly voidaan valita ja se pelaa kierroksen
    Select From List By Label    css:#mode    Sinä vastaan muistava tekoäly
    Click Element    css:button[data-move="p"]
    Wait Until Element Contains    css:#player-score    1
    Element Should Contain    css:.round-result    Sinä voitit kierroksen!

Kaksinpeli pyytää molempien pelaajien siirrot
    Select From List By Label    css:#mode    Kaksi pelaajaa
    Wait Until Element Contains    css:#player-label    PELAAJA 1
    Click Element    css:button[data-move="k"]
    Element Text Should Be    css:#move-instruction    PELAAJA 2, VALITSE SIIRTOSI
    Click Element    css:button[data-opponent-move="s"]
    Wait Until Element Contains    css:#player-score    1
    Element Should Contain    css:.round-result    Pelaaja 1 voitti kierroksen!
    Element Should Contain    css:.round-result    Kivi vastaan Sakset.

Aloita alusta nollaa pisteet
    Click Element    css:button[data-move="k"]
    Wait Until Element Contains    css:#opponent-score    1
    Click Element    css:#reset
    Wait Until Element Contains    css:#player-score    0
    Element Text Should Be    css:#opponent-score    0
    Element Text Should Be    css:#draw-score    0 TASAPELIÄ

Tasapeli kasvattaa tasapelien määrää
    Click Element    css:button[data-move="p"]
    Wait Until Element Contains    css:#draw-score    1 TASAPELI
    Element Should Contain    css:.round-result    Tasapeli!

*** Keywords ***
Käynnistä sovellus
    ${python}=    Evaluate    sys.executable    modules=sys
    Start Process    ${python}    src/web.py    cwd=${PROJECT_ROOT}    alias=kps-palvelin
    Wait Until Keyword Succeeds    10 s    250 ms    Palvelin vastaa

Avaa uusi pelisivu
    Open Browser    ${BASE_URL}    chrome    options=add_argument("--headless=new")
    Wait Until Element Is Visible    css:#player-score    timeout=5 s

Sulje sovellus
    Close All Browsers
    Terminate Process    kps-palvelin    kill=True

Palvelin vastaa
    ${python}=    Evaluate    sys.executable    modules=sys
    ${tulos}=    Run Process    ${python}    -c    import urllib.request; urllib.request.urlopen('${BASE_URL}')
    Should Be Equal As Integers    ${tulos.rc}    0
