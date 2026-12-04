:- use_module(library(scasp)).

% Fatos
ave(papagaio).
ave(pinguim).
ave(ave_resgatada).
em_observacao(ave_resgatada).

% Ev. Negativas
-voa(pinguim).

% Regras
voa(X) :-
    ave(X),
    not -voa(X),
    not em_observacao(X).

% Def. Query
cercado_sem_teto(X) :-
    -voa(X).

quarentena(X) :-
    ave(X),
    not voa(X),
    not -voa(X).

% Query
%?- cercado_sem_teto(X).
%?- quarentena(X).
%?- not voa(X).