// Generated from c:/Users/iuryf/Projetos/UFPI/cmpl-final/gen/LiteScript.g4 by ANTLR 4.13.1
import org.antlr.v4.runtime.tree.ParseTreeListener;

/**
 * This interface defines a complete listener for a parse tree produced by
 * {@link LiteScriptParser}.
 */
public interface LiteScriptListener extends ParseTreeListener {
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#prog}.
	 * @param ctx the parse tree
	 */
	void enterProg(LiteScriptParser.ProgContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#prog}.
	 * @param ctx the parse tree
	 */
	void exitProg(LiteScriptParser.ProgContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#lineSep}.
	 * @param ctx the parse tree
	 */
	void enterLineSep(LiteScriptParser.LineSepContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#lineSep}.
	 * @param ctx the parse tree
	 */
	void exitLineSep(LiteScriptParser.LineSepContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#statBlock}.
	 * @param ctx the parse tree
	 */
	void enterStatBlock(LiteScriptParser.StatBlockContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#statBlock}.
	 * @param ctx the parse tree
	 */
	void exitStatBlock(LiteScriptParser.StatBlockContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#stat}.
	 * @param ctx the parse tree
	 */
	void enterStat(LiteScriptParser.StatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#stat}.
	 * @param ctx the parse tree
	 */
	void exitStat(LiteScriptParser.StatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#finalStat}.
	 * @param ctx the parse tree
	 */
	void enterFinalStat(LiteScriptParser.FinalStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#finalStat}.
	 * @param ctx the parse tree
	 */
	void exitFinalStat(LiteScriptParser.FinalStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#vecShape}.
	 * @param ctx the parse tree
	 */
	void enterVecShape(LiteScriptParser.VecShapeContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#vecShape}.
	 * @param ctx the parse tree
	 */
	void exitVecShape(LiteScriptParser.VecShapeContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#type}.
	 * @param ctx the parse tree
	 */
	void enterType(LiteScriptParser.TypeContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#type}.
	 * @param ctx the parse tree
	 */
	void exitType(LiteScriptParser.TypeContext ctx);
	/**
	 * Enter a parse tree produced by the {@code varDecl}
	 * labeled alternative in {@link LiteScriptParser#varConstDecl}.
	 * @param ctx the parse tree
	 */
	void enterVarDecl(LiteScriptParser.VarDeclContext ctx);
	/**
	 * Exit a parse tree produced by the {@code varDecl}
	 * labeled alternative in {@link LiteScriptParser#varConstDecl}.
	 * @param ctx the parse tree
	 */
	void exitVarDecl(LiteScriptParser.VarDeclContext ctx);
	/**
	 * Enter a parse tree produced by the {@code varListDecl}
	 * labeled alternative in {@link LiteScriptParser#varConstDecl}.
	 * @param ctx the parse tree
	 */
	void enterVarListDecl(LiteScriptParser.VarListDeclContext ctx);
	/**
	 * Exit a parse tree produced by the {@code varListDecl}
	 * labeled alternative in {@link LiteScriptParser#varConstDecl}.
	 * @param ctx the parse tree
	 */
	void exitVarListDecl(LiteScriptParser.VarListDeclContext ctx);
	/**
	 * Enter a parse tree produced by the {@code constDecl}
	 * labeled alternative in {@link LiteScriptParser#varConstDecl}.
	 * @param ctx the parse tree
	 */
	void enterConstDecl(LiteScriptParser.ConstDeclContext ctx);
	/**
	 * Exit a parse tree produced by the {@code constDecl}
	 * labeled alternative in {@link LiteScriptParser#varConstDecl}.
	 * @param ctx the parse tree
	 */
	void exitConstDecl(LiteScriptParser.ConstDeclContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#varConstAccess}.
	 * @param ctx the parse tree
	 */
	void enterVarConstAccess(LiteScriptParser.VarConstAccessContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#varConstAccess}.
	 * @param ctx the parse tree
	 */
	void exitVarConstAccess(LiteScriptParser.VarConstAccessContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#vecAccess}.
	 * @param ctx the parse tree
	 */
	void enterVecAccess(LiteScriptParser.VecAccessContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#vecAccess}.
	 * @param ctx the parse tree
	 */
	void exitVecAccess(LiteScriptParser.VecAccessContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#vecIndex}.
	 * @param ctx the parse tree
	 */
	void enterVecIndex(LiteScriptParser.VecIndexContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#vecIndex}.
	 * @param ctx the parse tree
	 */
	void exitVecIndex(LiteScriptParser.VecIndexContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#classDecl}.
	 * @param ctx the parse tree
	 */
	void enterClassDecl(LiteScriptParser.ClassDeclContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#classDecl}.
	 * @param ctx the parse tree
	 */
	void exitClassDecl(LiteScriptParser.ClassDeclContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#classAttr}.
	 * @param ctx the parse tree
	 */
	void enterClassAttr(LiteScriptParser.ClassAttrContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#classAttr}.
	 * @param ctx the parse tree
	 */
	void exitClassAttr(LiteScriptParser.ClassAttrContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#classConstructor}.
	 * @param ctx the parse tree
	 */
	void enterClassConstructor(LiteScriptParser.ClassConstructorContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#classConstructor}.
	 * @param ctx the parse tree
	 */
	void exitClassConstructor(LiteScriptParser.ClassConstructorContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#classMethod}.
	 * @param ctx the parse tree
	 */
	void enterClassMethod(LiteScriptParser.ClassMethodContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#classMethod}.
	 * @param ctx the parse tree
	 */
	void exitClassMethod(LiteScriptParser.ClassMethodContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#attrAccess}.
	 * @param ctx the parse tree
	 */
	void enterAttrAccess(LiteScriptParser.AttrAccessContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#attrAccess}.
	 * @param ctx the parse tree
	 */
	void exitAttrAccess(LiteScriptParser.AttrAccessContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#methodCall}.
	 * @param ctx the parse tree
	 */
	void enterMethodCall(LiteScriptParser.MethodCallContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#methodCall}.
	 * @param ctx the parse tree
	 */
	void exitMethodCall(LiteScriptParser.MethodCallContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#thisAttrAccess}.
	 * @param ctx the parse tree
	 */
	void enterThisAttrAccess(LiteScriptParser.ThisAttrAccessContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#thisAttrAccess}.
	 * @param ctx the parse tree
	 */
	void exitThisAttrAccess(LiteScriptParser.ThisAttrAccessContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#thisMethodCall}.
	 * @param ctx the parse tree
	 */
	void enterThisMethodCall(LiteScriptParser.ThisMethodCallContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#thisMethodCall}.
	 * @param ctx the parse tree
	 */
	void exitThisMethodCall(LiteScriptParser.ThisMethodCallContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#newObject}.
	 * @param ctx the parse tree
	 */
	void enterNewObject(LiteScriptParser.NewObjectContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#newObject}.
	 * @param ctx the parse tree
	 */
	void exitNewObject(LiteScriptParser.NewObjectContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#funcDecl}.
	 * @param ctx the parse tree
	 */
	void enterFuncDecl(LiteScriptParser.FuncDeclContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#funcDecl}.
	 * @param ctx the parse tree
	 */
	void exitFuncDecl(LiteScriptParser.FuncDeclContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#funcType}.
	 * @param ctx the parse tree
	 */
	void enterFuncType(LiteScriptParser.FuncTypeContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#funcType}.
	 * @param ctx the parse tree
	 */
	void exitFuncType(LiteScriptParser.FuncTypeContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#paramList}.
	 * @param ctx the parse tree
	 */
	void enterParamList(LiteScriptParser.ParamListContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#paramList}.
	 * @param ctx the parse tree
	 */
	void exitParamList(LiteScriptParser.ParamListContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#returnStat}.
	 * @param ctx the parse tree
	 */
	void enterReturnStat(LiteScriptParser.ReturnStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#returnStat}.
	 * @param ctx the parse tree
	 */
	void exitReturnStat(LiteScriptParser.ReturnStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#funcCall}.
	 * @param ctx the parse tree
	 */
	void enterFuncCall(LiteScriptParser.FuncCallContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#funcCall}.
	 * @param ctx the parse tree
	 */
	void exitFuncCall(LiteScriptParser.FuncCallContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#argList}.
	 * @param ctx the parse tree
	 */
	void enterArgList(LiteScriptParser.ArgListContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#argList}.
	 * @param ctx the parse tree
	 */
	void exitArgList(LiteScriptParser.ArgListContext ctx);
	/**
	 * Enter a parse tree produced by the {@code varAssign}
	 * labeled alternative in {@link LiteScriptParser#assignStat}.
	 * @param ctx the parse tree
	 */
	void enterVarAssign(LiteScriptParser.VarAssignContext ctx);
	/**
	 * Exit a parse tree produced by the {@code varAssign}
	 * labeled alternative in {@link LiteScriptParser#assignStat}.
	 * @param ctx the parse tree
	 */
	void exitVarAssign(LiteScriptParser.VarAssignContext ctx);
	/**
	 * Enter a parse tree produced by the {@code attrAssign}
	 * labeled alternative in {@link LiteScriptParser#assignStat}.
	 * @param ctx the parse tree
	 */
	void enterAttrAssign(LiteScriptParser.AttrAssignContext ctx);
	/**
	 * Exit a parse tree produced by the {@code attrAssign}
	 * labeled alternative in {@link LiteScriptParser#assignStat}.
	 * @param ctx the parse tree
	 */
	void exitAttrAssign(LiteScriptParser.AttrAssignContext ctx);
	/**
	 * Enter a parse tree produced by the {@code thisAttrAssign}
	 * labeled alternative in {@link LiteScriptParser#assignStat}.
	 * @param ctx the parse tree
	 */
	void enterThisAttrAssign(LiteScriptParser.ThisAttrAssignContext ctx);
	/**
	 * Exit a parse tree produced by the {@code thisAttrAssign}
	 * labeled alternative in {@link LiteScriptParser#assignStat}.
	 * @param ctx the parse tree
	 */
	void exitThisAttrAssign(LiteScriptParser.ThisAttrAssignContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#incDecStat}.
	 * @param ctx the parse tree
	 */
	void enterIncDecStat(LiteScriptParser.IncDecStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#incDecStat}.
	 * @param ctx the parse tree
	 */
	void exitIncDecStat(LiteScriptParser.IncDecStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#ifStat}.
	 * @param ctx the parse tree
	 */
	void enterIfStat(LiteScriptParser.IfStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#ifStat}.
	 * @param ctx the parse tree
	 */
	void exitIfStat(LiteScriptParser.IfStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#forStat}.
	 * @param ctx the parse tree
	 */
	void enterForStat(LiteScriptParser.ForStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#forStat}.
	 * @param ctx the parse tree
	 */
	void exitForStat(LiteScriptParser.ForStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#forLeftStat}.
	 * @param ctx the parse tree
	 */
	void enterForLeftStat(LiteScriptParser.ForLeftStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#forLeftStat}.
	 * @param ctx the parse tree
	 */
	void exitForLeftStat(LiteScriptParser.ForLeftStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#forRightStat}.
	 * @param ctx the parse tree
	 */
	void enterForRightStat(LiteScriptParser.ForRightStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#forRightStat}.
	 * @param ctx the parse tree
	 */
	void exitForRightStat(LiteScriptParser.ForRightStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#whileStat}.
	 * @param ctx the parse tree
	 */
	void enterWhileStat(LiteScriptParser.WhileStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#whileStat}.
	 * @param ctx the parse tree
	 */
	void exitWhileStat(LiteScriptParser.WhileStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#breakStat}.
	 * @param ctx the parse tree
	 */
	void enterBreakStat(LiteScriptParser.BreakStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#breakStat}.
	 * @param ctx the parse tree
	 */
	void exitBreakStat(LiteScriptParser.BreakStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#printStat}.
	 * @param ctx the parse tree
	 */
	void enterPrintStat(LiteScriptParser.PrintStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#printStat}.
	 * @param ctx the parse tree
	 */
	void exitPrintStat(LiteScriptParser.PrintStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#inputStat}.
	 * @param ctx the parse tree
	 */
	void enterInputStat(LiteScriptParser.InputStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#inputStat}.
	 * @param ctx the parse tree
	 */
	void exitInputStat(LiteScriptParser.InputStatContext ctx);
	/**
	 * Enter a parse tree produced by {@link LiteScriptParser#castStat}.
	 * @param ctx the parse tree
	 */
	void enterCastStat(LiteScriptParser.CastStatContext ctx);
	/**
	 * Exit a parse tree produced by {@link LiteScriptParser#castStat}.
	 * @param ctx the parse tree
	 */
	void exitCastStat(LiteScriptParser.CastStatContext ctx);
	/**
	 * Enter a parse tree produced by the {@code strExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterStrExpr(LiteScriptParser.StrExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code strExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitStrExpr(LiteScriptParser.StrExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code newExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterNewExpr(LiteScriptParser.NewExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code newExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitNewExpr(LiteScriptParser.NewExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code incOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterIncOpExpr(LiteScriptParser.IncOpExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code incOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitIncOpExpr(LiteScriptParser.IncOpExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code intExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterIntExpr(LiteScriptParser.IntExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code intExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitIntExpr(LiteScriptParser.IntExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code funcExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterFuncExpr(LiteScriptParser.FuncExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code funcExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitFuncExpr(LiteScriptParser.FuncExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code nullExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterNullExpr(LiteScriptParser.NullExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code nullExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitNullExpr(LiteScriptParser.NullExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code relOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterRelOpExpr(LiteScriptParser.RelOpExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code relOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitRelOpExpr(LiteScriptParser.RelOpExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code realExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterRealExpr(LiteScriptParser.RealExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code realExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitRealExpr(LiteScriptParser.RealExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code varConstExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterVarConstExpr(LiteScriptParser.VarConstExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code varConstExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitVarConstExpr(LiteScriptParser.VarConstExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code parensExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterParensExpr(LiteScriptParser.ParensExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code parensExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitParensExpr(LiteScriptParser.ParensExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code logicOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterLogicOpExpr(LiteScriptParser.LogicOpExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code logicOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitLogicOpExpr(LiteScriptParser.LogicOpExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code unaryOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterUnaryOpExpr(LiteScriptParser.UnaryOpExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code unaryOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitUnaryOpExpr(LiteScriptParser.UnaryOpExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code thisMethodExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterThisMethodExpr(LiteScriptParser.ThisMethodExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code thisMethodExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitThisMethodExpr(LiteScriptParser.ThisMethodExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code mulOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterMulOpExpr(LiteScriptParser.MulOpExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code mulOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitMulOpExpr(LiteScriptParser.MulOpExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code expOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterExpOpExpr(LiteScriptParser.ExpOpExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code expOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitExpOpExpr(LiteScriptParser.ExpOpExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code methodExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterMethodExpr(LiteScriptParser.MethodExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code methodExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitMethodExpr(LiteScriptParser.MethodExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code attrExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterAttrExpr(LiteScriptParser.AttrExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code attrExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitAttrExpr(LiteScriptParser.AttrExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code thisAttrExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterThisAttrExpr(LiteScriptParser.ThisAttrExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code thisAttrExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitThisAttrExpr(LiteScriptParser.ThisAttrExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code addOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterAddOpExpr(LiteScriptParser.AddOpExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code addOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitAddOpExpr(LiteScriptParser.AddOpExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code boolExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterBoolExpr(LiteScriptParser.BoolExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code boolExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitBoolExpr(LiteScriptParser.BoolExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code notOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterNotOpExpr(LiteScriptParser.NotOpExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code notOpExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitNotOpExpr(LiteScriptParser.NotOpExprContext ctx);
	/**
	 * Enter a parse tree produced by the {@code idExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void enterIdExpr(LiteScriptParser.IdExprContext ctx);
	/**
	 * Exit a parse tree produced by the {@code idExpr}
	 * labeled alternative in {@link LiteScriptParser#expr}.
	 * @param ctx the parse tree
	 */
	void exitIdExpr(LiteScriptParser.IdExprContext ctx);
}