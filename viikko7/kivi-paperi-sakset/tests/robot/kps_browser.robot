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
    Element Text Should Be    css:#win-condition    Vähintään 3 kierrosvoittoa ja 2 pisteen johto voittaa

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

Kolme kierrosvoittoa kahden pisteen erolla päättää pelin
    Pelaa ja odota pisteisiin    s    1
    Pelaa ja odota pisteisiin    k    2
    Pelaa ja odota pisteisiin    p    3
    Wait Until Element Contains    css:.round-result    Sinä voitit pelin kahden pisteen erolla!
    ${reset_luokat}=    Get Element Attribute    css:#reset    class
    Should Contain    ${reset_luokat}    reset-button-prominent
    Element Should Be Disabled    css:button[data-move="k"]
    Element Should Be Disabled    css:button[data-move="p"]
    Element Should Be Disabled    css:button[data-move="s"]
    Element Text Should Be    css:#player-score    3

Peli voidaan aloittaa uudelleen voiton jälkeen
    Pelaa ja odota pisteisiin    s    1
    Pelaa ja odota pisteisiin    k    2
    Pelaa ja odota pisteisiin    p    3
    Wait Until Element Contains    css:.round-result    Sinä voitit pelin kahden pisteen erolla!
    Click Element    css:#reset
    Wait Until Element Contains    css:#player-score    0
    Element Should Be Enabled    css:button[data-move="k"]
    ${reset_luokat}=    Get Element Attribute    css:#reset    class
    Should Not Contain    ${reset_luokat}    reset-button-prominent

Kolme tekoälyn kierrosvoittoa kahden pisteen erolla päättää pelin
    Pelaa ja odota vastustajan pisteisiin    k    1
    Pelaa ja odota vastustajan pisteisiin    p    2
    Pelaa ja odota vastustajan pisteisiin    s    3
    Wait Until Element Contains    css:.round-result    Tietokone voitti pelin kahden pisteen erolla!
    Element Should Be Disabled    css:button[data-move="k"]
    Element Text Should Be    css:#opponent-score    3

Peli jatkuu kunnes johdon ero on kaksi kierrosvoittoa
    Select From List By Label    css:#mode    Kaksi pelaajaa
    Pelaa kaksinpelissa ja odota tulosta    s    1    0
    Pelaa kaksinpelissa ja odota tulosta    s    2    0
    Pelaa kaksinpelissa ja odota tulosta    p    2    1
    Pelaa kaksinpelissa ja odota tulosta    p    2    2
    Pelaa kaksinpelissa ja odota tulosta    s    3    2
    Element Should Be Enabled    css:button[data-move="k"]
    ${reset_luokat}=    Get Element Attribute    css:#reset    class
    Should Not Contain    ${reset_luokat}    reset-button-prominent
    Pelaa kaksinpelissa ja odota tulosta    s    4    2
    Wait Until Element Contains    css:.round-result    Pelaaja 1 voitti pelin kahden pisteen erolla!
    Element Should Be Disabled    css:button[data-move="k"]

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

Pelaa ja odota pisteisiin
    [Arguments]    ${siirto}    ${pisteet}
    Click Element    css:button[data-move="${siirto}"]
    Wait Until Element Contains    css:#player-score    ${pisteet}    timeout=5 s

Pelaa ja odota vastustajan pisteisiin
    [Arguments]    ${siirto}    ${pisteet}
    Click Element    css:button[data-move="${siirto}"]
    Wait Until Element Contains    css:#opponent-score    ${pisteet}    timeout=5 s

Pelaa kaksinpelissa ja odota tulosta
    [Arguments]    ${vastustajan_siirto}    ${pelaajan_pisteet}    ${vastustajan_pisteet}
    Click Element    css:button[data-move="k"]
    Click Element    css:button[data-opponent-move="${vastustajan_siirto}"]
    Wait Until Keyword Succeeds    5 s    100 ms    Element Text Should Be    css:#player-score    ${pelaajan_pisteet}
    Element Text Should Be    css:#opponent-score    ${vastustajan_pisteet}
