:- use_module(library(scasp)).

% Fatos
ave(papagaio).
ave(pinguim).
ave(ave_resgatada).
em_observacao(ave_resgatada).

% Ev. Negativas
nao_voa_comprovado(pinguim).

% Regras
voa(X) :-
    ave(X),
    \+ nao_voa_comprovado(X),
    \+ em_observacao(X).

% Def. Query
cercado_sem_teto(X) :-
    \+ voa(X).

quarentena(X) :-
    ave(X),
    \+ voa(X),
    \+ (\+ voa(X)).

% Query (executar no prompt interativo após carregar o arquivo)
% ?- cercado_sem_teto(X).
% ?- quarentena(X).
% ?- \+ voa(X).