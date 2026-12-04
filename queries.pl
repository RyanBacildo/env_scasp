
% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    obrigacao(X).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    permissao(X).
Prolog

% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    funcionalidade(X).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    representante(X, Y).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    parcela(X, Y).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    multa_diaria(X).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    prazo_entrega(X).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    prazo_correcao_erros(X).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    contrato_valido.


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    partes_de_acordo.


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    obrigacao(contratada_entregar_sistema).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    obrigacao(contratante_pagar_valor_total).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    permissao(contratada_suspender_servicos).


% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    permissao(parte_prejudicada_rescindir_imediatamente).
