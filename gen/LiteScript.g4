grammar LiteScript;

// REGRAS PRINCIPAIS

prog: statBlock EOF;

lineSep: NL* ';' NL* | NL+;

statBlock: NL* stat* finalStat;

stat: (
		varConstDecl
		| assignStat
		| funcCall
		| returnStat
		| breakStat
		| methodCall
		| thisMethodCall
		| incDecStat
	) lineSep
	| (classDecl | funcDecl | ifStat | forStat | whileStat) lineSep?;

finalStat: (
		varConstDecl
		| assignStat
		| funcCall
		| returnStat
		| breakStat
		| methodCall
		| thisMethodCall
		| incDecStat
		| classDecl
		| funcDecl
		| ifStat
		| forStat
		| whileStat
	) lineSep?;

// VARIÁVEIS E CONSTANTES

vecShape: ('[' INT ']')+;

type: (PRIMTYPE | ID) vecShape?;

varConstDecl:
	LET type ID (ASSIGNOP (expr | vecInst))?	# varDecl
	| LET type ID (',' ID)*						# varListDecl
	| CONST type ID ASSIGNOP (expr | vecInst)	# constDecl;

varConstAccess: ID | vecAccess;

vecAccess: ID ('[' expr ']')+;

vecInst: '[' ((expr | vecInst) (',' (expr | vecInst))*)? ']';

// CLASSES

classDecl:
	CLASS ID '{' NL? classAttr+ classConstructor classMethod* '}';

classAttr: type ID lineSep;

classConstructor:
	ID CONSTRUCTOR '(' paramList? ')' '{' statBlock '}' lineSep?;

classMethod:
	funcType ID '(' paramList? ')' '{' statBlock '}' lineSep?;

attrAccess: varConstAccess ('.' varConstAccess)+;

methodCall:
	varConstAccess ('.' varConstAccess)* '.' ID '(' argList? ')';

thisAttrAccess: THIS ('.' varConstAccess)+;

thisMethodCall:
	THIS ('.' varConstAccess)* '.' ID '(' argList? ')';

newObject: NEW ID '(' argList? ')';

// FUNÇÕES

funcDecl:
	FUNCTION funcType (ID) '(' paramList? ')' '{' statBlock '}';

funcType: type | VOID;

paramList: type ID (',' type ID)*;

returnStat: RETURN expr?;

funcCall:
	ID '(' argList? ')'
	| printStat
	| inputStat
	| castStat;

argList: expr (',' expr)*;

// ATRIBUIÇÕES

assignStat:
	varConstAccess ASSIGNOP expr	# varAssign
	| attrAccess ASSIGNOP expr		# attrAssign
	| thisAttrAccess ASSIGNOP expr	# thisAttrAssign;

incDecStat:
	INCOP varConstAccess	# incOpVarAccess
	| INCOP attrAccess		# incOpAttrAccess
	| INCOP thisAttrAccess	# incOpThisAttrAccess;

// CONTROLE DE FLUXO

ifStat:
	IF '(' expr ')' '{' statBlock '}' NL* (
		ELSE IF '(' expr ')' '{' statBlock '}' NL*
	)* (ELSE '{' statBlock '}')?;

forStat:
	FOR '(' forLeftStat? ';' expr? ';' forRightStat? ')' '{' statBlock '}';

forLeftStat: varConstDecl | assignStat | expr | incDecStat;

forRightStat: assignStat | expr | incDecStat;

whileStat: WHILE '(' expr ')' '{' statBlock '}';

breakStat: BREAK;

// FUNÇÕES NATIVAS

printStat: PRINT '(' expr (',' expr)* ')';

inputStat: INPUT '(' ID (',' ID)* ')';

castStat: PRIMTYPE '(' expr ')';

// EXPRESSÕES

expr:
	NOT expr			# notOpExpr
	| ADDOP expr		# unaryOpExpr
	| incDecStat		# incOpExpr
	| expr (EXP expr)+	# expOpExpr
	| expr MULOP expr	# mulOpExpr
	| expr ADDOP expr	# addOpExpr
	| expr RELOP expr	# relOpExpr
	| expr LOGICOP expr	# logicOpExpr
	| INT				# intExpr
	| REAL				# realExpr
	| BOOL				# boolExpr
	| STR				# strExpr
	| NULL				# nullExpr
	| varConstAccess	# varConstExpr
	| attrAccess		# attrExpr
	| methodCall		# methodExpr
	| thisAttrAccess	# thisAttrExpr
	| newObject			# newExpr
	| thisMethodCall	# thisMethodExpr
	| funcCall			# funcExpr
	| '(' expr ')'		# parensExpr;

// PALAVRAS-CHAVE
LET: 'let';
CONST: 'const';
NEW: 'new';
IF: 'if';
ELSE: 'else';
FOR: 'for';
WHILE: 'while';
BREAK: 'break';
FUNCTION: 'function';
RETURN: 'return';
CLASS: 'class';
THIS: 'this';
CONSTRUCTOR: 'constructor';
PRINT: 'print';
INPUT: 'input';

// LITERAIS & IDENTIFICADORES
PRIMTYPE: 'int' | 'real' | 'str' | 'bool';
VOID: 'void';
NULL: 'null';
INT: [0-9]+;
REAL: [0-9]+ ('.' [0-9]+)? ([eE] [+-]? [0-9]+)?;
BOOL: 'true' | 'false';
STR: '"' (~["\\\r\n] | '\\' .)* '"';
ID: [_a-zA-Z][_a-zA-Z0-9]*;

// OPERADORES
NOT: '!';
INCOP: '++' | '--';
ADDOP: [+-];
MULOP: [*/%];
EXP: '**';
RELOP: '<' | '<=' | '>' | '>=' | '==' | '!=';
LOGICOP: '&&' | '||';
ASSIGNOP:
	'='
	| '+='
	| '-='
	| '*='
	| '/='
	| '&&='
	| '||='
	| '%=';

COMMENT: '//' ~[\r\n]* -> skip; // channel(HIDDEN)
WS: [ \t]+ -> skip;
NL: [\n\r][ \t\n\r]*;