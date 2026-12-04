:- use_module(library(scasp)).

% 1. Fatos ---

contrato(001_2026).

contratante(empresa_alfa).
contratada(beta_sistemas).

representante(empresa_alfa, joao_silva).
representante(beta_sistemas, maria_souza).

objeto(desenvolvimento_sistema_estoque).

funcionalidade(cadastro_produtos).
funcionalidade(controle_quantidade).
funcionalidade(emissao_relatorios).

prazo_entrega(15_12_2026).
prazo_correcao_erros('30_dias').

valor_total(5000).
parcela(1, 2500).
parcela(2, 2500).

pagamento_primeira_parcela(assinatura_contrato).
pagamento_segunda_parcela(entrega_sistema).

multa_diaria(100).
prazo_atraso_pagamento('10_dias').

aviso_previo_rescisao('15_dias').

validade(assinatura_contrato).

local(sao_paulo).
data(23_11_2026).

% 2. --- Ev. Negativas ---

% O documento nao apresenta evidencias de descumprimento.
% Nao existem fatos que indiquem atraso na entrega,
% atraso no pagamento ou descumprimento contratual.

-atraso_entrega_sem_justificativa.
-atraso_pagamento_superior_10_dias.
-descumprimento_contratual.

atraso_entrega_sem_justificativa :- fail.
atraso_pagamento_superior_10_dias :- fail.
descumprimento_contratual :- fail.

% 3. --- Regras ---

obrigacao(contratada_desenvolver_sistema) :-
    objeto(desenvolvimento_sistema_estoque).

obrigacao(contratada_cadastrar_produtos) :-
    funcionalidade(cadastro_produtos).

obrigacao(contratada_controlar_quantidade) :-
    funcionalidade(controle_quantidade).

obrigacao(contratada_emitir_relatorios) :-
    funcionalidade(emissao_relatorios).

obrigacao(contratada_entregar_sistema) :-
    prazo_entrega(15_12_2026).

obrigacao(contratante_fornecer_requisitos) :-
    contratante(empresa_alfa).

obrigacao(contratada_corrigir_erros) :-
    prazo_correcao_erros('30_dias').

obrigacao(contratante_pagar_valor_total) :-
    valor_total(5000).

obrigacao(contratante_pagar_primeira_parcela) :-
    parcela(1, 2500),
    pagamento_primeira_parcela(assinatura_contrato).

obrigacao(contratante_pagar_segunda_parcela) :-
    parcela(2, 2500),
    pagamento_segunda_parcela(entrega_sistema).

obrigacao(contratada_pagar_multa) :-
    atraso_entrega_sem_justificativa,
    multa_diaria(100).

permissao(contratada_suspender_servicos) :-
    atraso_pagamento_superior_10_dias.

permissao(parte_rescindir_contrato) :-
    aviso_previo_rescisao('15_dias').

permissao(parte_prejudicada_rescindir_imediatamente) :-
    descumprimento_contratual.

contrato_valido :-
    validade(assinatura_contrato).

partes_de_acordo :-
    contratante(empresa_alfa),
    contratada(beta_sistemas).

% 4. --- Query ---

?- q(X).

% 5. --- Query Definition ---

q(X) :-
    parcela(X, Y).

