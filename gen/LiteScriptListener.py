# Generated from C:/Users/iuryf/Projetos/UFPI/cmpl-final/gen/LiteScript.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .LiteScriptParser import LiteScriptParser
else:
    from LiteScriptParser import LiteScriptParser

# This class defines a complete listener for a parse tree produced by LiteScriptParser.
class LiteScriptListener(ParseTreeListener):

    # Enter a parse tree produced by LiteScriptParser#prog.
    def enterProg(self, ctx:LiteScriptParser.ProgContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#prog.
    def exitProg(self, ctx:LiteScriptParser.ProgContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#lineSep.
    def enterLineSep(self, ctx:LiteScriptParser.LineSepContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#lineSep.
    def exitLineSep(self, ctx:LiteScriptParser.LineSepContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#statBlock.
    def enterStatBlock(self, ctx:LiteScriptParser.StatBlockContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#statBlock.
    def exitStatBlock(self, ctx:LiteScriptParser.StatBlockContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#stat.
    def enterStat(self, ctx:LiteScriptParser.StatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#stat.
    def exitStat(self, ctx:LiteScriptParser.StatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#finalStat.
    def enterFinalStat(self, ctx:LiteScriptParser.FinalStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#finalStat.
    def exitFinalStat(self, ctx:LiteScriptParser.FinalStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#vecShape.
    def enterVecShape(self, ctx:LiteScriptParser.VecShapeContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#vecShape.
    def exitVecShape(self, ctx:LiteScriptParser.VecShapeContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#type.
    def enterType(self, ctx:LiteScriptParser.TypeContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#type.
    def exitType(self, ctx:LiteScriptParser.TypeContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#varDecl.
    def enterVarDecl(self, ctx:LiteScriptParser.VarDeclContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#varDecl.
    def exitVarDecl(self, ctx:LiteScriptParser.VarDeclContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#varListDecl.
    def enterVarListDecl(self, ctx:LiteScriptParser.VarListDeclContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#varListDecl.
    def exitVarListDecl(self, ctx:LiteScriptParser.VarListDeclContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#constDecl.
    def enterConstDecl(self, ctx:LiteScriptParser.ConstDeclContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#constDecl.
    def exitConstDecl(self, ctx:LiteScriptParser.ConstDeclContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#varConstAccess.
    def enterVarConstAccess(self, ctx:LiteScriptParser.VarConstAccessContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#varConstAccess.
    def exitVarConstAccess(self, ctx:LiteScriptParser.VarConstAccessContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#vecAccess.
    def enterVecAccess(self, ctx:LiteScriptParser.VecAccessContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#vecAccess.
    def exitVecAccess(self, ctx:LiteScriptParser.VecAccessContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#vecInst.
    def enterVecInst(self, ctx:LiteScriptParser.VecInstContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#vecInst.
    def exitVecInst(self, ctx:LiteScriptParser.VecInstContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#classDecl.
    def enterClassDecl(self, ctx:LiteScriptParser.ClassDeclContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#classDecl.
    def exitClassDecl(self, ctx:LiteScriptParser.ClassDeclContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#classAttr.
    def enterClassAttr(self, ctx:LiteScriptParser.ClassAttrContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#classAttr.
    def exitClassAttr(self, ctx:LiteScriptParser.ClassAttrContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#classConstructor.
    def enterClassConstructor(self, ctx:LiteScriptParser.ClassConstructorContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#classConstructor.
    def exitClassConstructor(self, ctx:LiteScriptParser.ClassConstructorContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#classMethod.
    def enterClassMethod(self, ctx:LiteScriptParser.ClassMethodContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#classMethod.
    def exitClassMethod(self, ctx:LiteScriptParser.ClassMethodContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#attrAccess.
    def enterAttrAccess(self, ctx:LiteScriptParser.AttrAccessContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#attrAccess.
    def exitAttrAccess(self, ctx:LiteScriptParser.AttrAccessContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#methodCall.
    def enterMethodCall(self, ctx:LiteScriptParser.MethodCallContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#methodCall.
    def exitMethodCall(self, ctx:LiteScriptParser.MethodCallContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#thisAttrAccess.
    def enterThisAttrAccess(self, ctx:LiteScriptParser.ThisAttrAccessContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#thisAttrAccess.
    def exitThisAttrAccess(self, ctx:LiteScriptParser.ThisAttrAccessContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#thisMethodCall.
    def enterThisMethodCall(self, ctx:LiteScriptParser.ThisMethodCallContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#thisMethodCall.
    def exitThisMethodCall(self, ctx:LiteScriptParser.ThisMethodCallContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#newObject.
    def enterNewObject(self, ctx:LiteScriptParser.NewObjectContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#newObject.
    def exitNewObject(self, ctx:LiteScriptParser.NewObjectContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#funcDecl.
    def enterFuncDecl(self, ctx:LiteScriptParser.FuncDeclContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#funcDecl.
    def exitFuncDecl(self, ctx:LiteScriptParser.FuncDeclContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#funcType.
    def enterFuncType(self, ctx:LiteScriptParser.FuncTypeContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#funcType.
    def exitFuncType(self, ctx:LiteScriptParser.FuncTypeContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#paramList.
    def enterParamList(self, ctx:LiteScriptParser.ParamListContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#paramList.
    def exitParamList(self, ctx:LiteScriptParser.ParamListContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#returnStat.
    def enterReturnStat(self, ctx:LiteScriptParser.ReturnStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#returnStat.
    def exitReturnStat(self, ctx:LiteScriptParser.ReturnStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#funcCall.
    def enterFuncCall(self, ctx:LiteScriptParser.FuncCallContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#funcCall.
    def exitFuncCall(self, ctx:LiteScriptParser.FuncCallContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#argList.
    def enterArgList(self, ctx:LiteScriptParser.ArgListContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#argList.
    def exitArgList(self, ctx:LiteScriptParser.ArgListContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#varAssign.
    def enterVarAssign(self, ctx:LiteScriptParser.VarAssignContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#varAssign.
    def exitVarAssign(self, ctx:LiteScriptParser.VarAssignContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#attrAssign.
    def enterAttrAssign(self, ctx:LiteScriptParser.AttrAssignContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#attrAssign.
    def exitAttrAssign(self, ctx:LiteScriptParser.AttrAssignContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#thisAttrAssign.
    def enterThisAttrAssign(self, ctx:LiteScriptParser.ThisAttrAssignContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#thisAttrAssign.
    def exitThisAttrAssign(self, ctx:LiteScriptParser.ThisAttrAssignContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#incOpVarAccess.
    def enterIncOpVarAccess(self, ctx:LiteScriptParser.IncOpVarAccessContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#incOpVarAccess.
    def exitIncOpVarAccess(self, ctx:LiteScriptParser.IncOpVarAccessContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#incOpAttrAccess.
    def enterIncOpAttrAccess(self, ctx:LiteScriptParser.IncOpAttrAccessContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#incOpAttrAccess.
    def exitIncOpAttrAccess(self, ctx:LiteScriptParser.IncOpAttrAccessContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#incOpThisAttrAccess.
    def enterIncOpThisAttrAccess(self, ctx:LiteScriptParser.IncOpThisAttrAccessContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#incOpThisAttrAccess.
    def exitIncOpThisAttrAccess(self, ctx:LiteScriptParser.IncOpThisAttrAccessContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#ifStat.
    def enterIfStat(self, ctx:LiteScriptParser.IfStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#ifStat.
    def exitIfStat(self, ctx:LiteScriptParser.IfStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#forStat.
    def enterForStat(self, ctx:LiteScriptParser.ForStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#forStat.
    def exitForStat(self, ctx:LiteScriptParser.ForStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#forLeftStat.
    def enterForLeftStat(self, ctx:LiteScriptParser.ForLeftStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#forLeftStat.
    def exitForLeftStat(self, ctx:LiteScriptParser.ForLeftStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#forRightStat.
    def enterForRightStat(self, ctx:LiteScriptParser.ForRightStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#forRightStat.
    def exitForRightStat(self, ctx:LiteScriptParser.ForRightStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#whileStat.
    def enterWhileStat(self, ctx:LiteScriptParser.WhileStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#whileStat.
    def exitWhileStat(self, ctx:LiteScriptParser.WhileStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#breakStat.
    def enterBreakStat(self, ctx:LiteScriptParser.BreakStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#breakStat.
    def exitBreakStat(self, ctx:LiteScriptParser.BreakStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#printStat.
    def enterPrintStat(self, ctx:LiteScriptParser.PrintStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#printStat.
    def exitPrintStat(self, ctx:LiteScriptParser.PrintStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#inputStat.
    def enterInputStat(self, ctx:LiteScriptParser.InputStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#inputStat.
    def exitInputStat(self, ctx:LiteScriptParser.InputStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#castStat.
    def enterCastStat(self, ctx:LiteScriptParser.CastStatContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#castStat.
    def exitCastStat(self, ctx:LiteScriptParser.CastStatContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#strExpr.
    def enterStrExpr(self, ctx:LiteScriptParser.StrExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#strExpr.
    def exitStrExpr(self, ctx:LiteScriptParser.StrExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#newExpr.
    def enterNewExpr(self, ctx:LiteScriptParser.NewExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#newExpr.
    def exitNewExpr(self, ctx:LiteScriptParser.NewExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#incOpExpr.
    def enterIncOpExpr(self, ctx:LiteScriptParser.IncOpExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#incOpExpr.
    def exitIncOpExpr(self, ctx:LiteScriptParser.IncOpExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#intExpr.
    def enterIntExpr(self, ctx:LiteScriptParser.IntExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#intExpr.
    def exitIntExpr(self, ctx:LiteScriptParser.IntExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#funcExpr.
    def enterFuncExpr(self, ctx:LiteScriptParser.FuncExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#funcExpr.
    def exitFuncExpr(self, ctx:LiteScriptParser.FuncExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#nullExpr.
    def enterNullExpr(self, ctx:LiteScriptParser.NullExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#nullExpr.
    def exitNullExpr(self, ctx:LiteScriptParser.NullExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#relOpExpr.
    def enterRelOpExpr(self, ctx:LiteScriptParser.RelOpExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#relOpExpr.
    def exitRelOpExpr(self, ctx:LiteScriptParser.RelOpExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#realExpr.
    def enterRealExpr(self, ctx:LiteScriptParser.RealExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#realExpr.
    def exitRealExpr(self, ctx:LiteScriptParser.RealExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#varConstExpr.
    def enterVarConstExpr(self, ctx:LiteScriptParser.VarConstExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#varConstExpr.
    def exitVarConstExpr(self, ctx:LiteScriptParser.VarConstExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#parensExpr.
    def enterParensExpr(self, ctx:LiteScriptParser.ParensExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#parensExpr.
    def exitParensExpr(self, ctx:LiteScriptParser.ParensExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#logicOpExpr.
    def enterLogicOpExpr(self, ctx:LiteScriptParser.LogicOpExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#logicOpExpr.
    def exitLogicOpExpr(self, ctx:LiteScriptParser.LogicOpExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#unaryOpExpr.
    def enterUnaryOpExpr(self, ctx:LiteScriptParser.UnaryOpExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#unaryOpExpr.
    def exitUnaryOpExpr(self, ctx:LiteScriptParser.UnaryOpExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#thisMethodExpr.
    def enterThisMethodExpr(self, ctx:LiteScriptParser.ThisMethodExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#thisMethodExpr.
    def exitThisMethodExpr(self, ctx:LiteScriptParser.ThisMethodExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#mulOpExpr.
    def enterMulOpExpr(self, ctx:LiteScriptParser.MulOpExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#mulOpExpr.
    def exitMulOpExpr(self, ctx:LiteScriptParser.MulOpExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#expOpExpr.
    def enterExpOpExpr(self, ctx:LiteScriptParser.ExpOpExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#expOpExpr.
    def exitExpOpExpr(self, ctx:LiteScriptParser.ExpOpExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#methodExpr.
    def enterMethodExpr(self, ctx:LiteScriptParser.MethodExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#methodExpr.
    def exitMethodExpr(self, ctx:LiteScriptParser.MethodExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#attrExpr.
    def enterAttrExpr(self, ctx:LiteScriptParser.AttrExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#attrExpr.
    def exitAttrExpr(self, ctx:LiteScriptParser.AttrExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#thisAttrExpr.
    def enterThisAttrExpr(self, ctx:LiteScriptParser.ThisAttrExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#thisAttrExpr.
    def exitThisAttrExpr(self, ctx:LiteScriptParser.ThisAttrExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#addOpExpr.
    def enterAddOpExpr(self, ctx:LiteScriptParser.AddOpExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#addOpExpr.
    def exitAddOpExpr(self, ctx:LiteScriptParser.AddOpExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#boolExpr.
    def enterBoolExpr(self, ctx:LiteScriptParser.BoolExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#boolExpr.
    def exitBoolExpr(self, ctx:LiteScriptParser.BoolExprContext):
        pass


    # Enter a parse tree produced by LiteScriptParser#notOpExpr.
    def enterNotOpExpr(self, ctx:LiteScriptParser.NotOpExprContext):
        pass

    # Exit a parse tree produced by LiteScriptParser#notOpExpr.
    def exitNotOpExpr(self, ctx:LiteScriptParser.NotOpExprContext):
        pass



del LiteScriptParser