# Generated from C:/Users/iuryf/Projetos/UFPI/cmpl-final/gen/LiteScript.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .LiteScriptParser import LiteScriptParser
else:
    from LiteScriptParser import LiteScriptParser

# This class defines a complete generic visitor for a parse tree produced by LiteScriptParser.

class LiteScriptVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by LiteScriptParser#prog.
    def visitProg(self, ctx:LiteScriptParser.ProgContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#lineSep.
    def visitLineSep(self, ctx:LiteScriptParser.LineSepContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#statBlock.
    def visitStatBlock(self, ctx:LiteScriptParser.StatBlockContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#stat.
    def visitStat(self, ctx:LiteScriptParser.StatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#finalStat.
    def visitFinalStat(self, ctx:LiteScriptParser.FinalStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#vecShape.
    def visitVecShape(self, ctx:LiteScriptParser.VecShapeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#type.
    def visitType(self, ctx:LiteScriptParser.TypeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#varDecl.
    def visitVarDecl(self, ctx:LiteScriptParser.VarDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#varListDecl.
    def visitVarListDecl(self, ctx:LiteScriptParser.VarListDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#constDecl.
    def visitConstDecl(self, ctx:LiteScriptParser.ConstDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#varConstAccess.
    def visitVarConstAccess(self, ctx:LiteScriptParser.VarConstAccessContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#vecAccess.
    def visitVecAccess(self, ctx:LiteScriptParser.VecAccessContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#vecInst.
    def visitVecInst(self, ctx:LiteScriptParser.VecInstContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#classDecl.
    def visitClassDecl(self, ctx:LiteScriptParser.ClassDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#classAttr.
    def visitClassAttr(self, ctx:LiteScriptParser.ClassAttrContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#classConstructor.
    def visitClassConstructor(self, ctx:LiteScriptParser.ClassConstructorContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#classMethod.
    def visitClassMethod(self, ctx:LiteScriptParser.ClassMethodContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#attrAccess.
    def visitAttrAccess(self, ctx:LiteScriptParser.AttrAccessContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#methodCall.
    def visitMethodCall(self, ctx:LiteScriptParser.MethodCallContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#thisAttrAccess.
    def visitThisAttrAccess(self, ctx:LiteScriptParser.ThisAttrAccessContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#thisMethodCall.
    def visitThisMethodCall(self, ctx:LiteScriptParser.ThisMethodCallContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#newObject.
    def visitNewObject(self, ctx:LiteScriptParser.NewObjectContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#funcDecl.
    def visitFuncDecl(self, ctx:LiteScriptParser.FuncDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#funcType.
    def visitFuncType(self, ctx:LiteScriptParser.FuncTypeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#paramList.
    def visitParamList(self, ctx:LiteScriptParser.ParamListContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#returnStat.
    def visitReturnStat(self, ctx:LiteScriptParser.ReturnStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#funcCall.
    def visitFuncCall(self, ctx:LiteScriptParser.FuncCallContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#argList.
    def visitArgList(self, ctx:LiteScriptParser.ArgListContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#varAssign.
    def visitVarAssign(self, ctx:LiteScriptParser.VarAssignContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#attrAssign.
    def visitAttrAssign(self, ctx:LiteScriptParser.AttrAssignContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#thisAttrAssign.
    def visitThisAttrAssign(self, ctx:LiteScriptParser.ThisAttrAssignContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#incOpVarAccess.
    def visitIncOpVarAccess(self, ctx:LiteScriptParser.IncOpVarAccessContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#incOpAttrAccess.
    def visitIncOpAttrAccess(self, ctx:LiteScriptParser.IncOpAttrAccessContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#incOpThisAttrAccess.
    def visitIncOpThisAttrAccess(self, ctx:LiteScriptParser.IncOpThisAttrAccessContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#ifStat.
    def visitIfStat(self, ctx:LiteScriptParser.IfStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#forStat.
    def visitForStat(self, ctx:LiteScriptParser.ForStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#forLeftStat.
    def visitForLeftStat(self, ctx:LiteScriptParser.ForLeftStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#forRightStat.
    def visitForRightStat(self, ctx:LiteScriptParser.ForRightStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#whileStat.
    def visitWhileStat(self, ctx:LiteScriptParser.WhileStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#breakStat.
    def visitBreakStat(self, ctx:LiteScriptParser.BreakStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#printStat.
    def visitPrintStat(self, ctx:LiteScriptParser.PrintStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#inputStat.
    def visitInputStat(self, ctx:LiteScriptParser.InputStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#castStat.
    def visitCastStat(self, ctx:LiteScriptParser.CastStatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#strExpr.
    def visitStrExpr(self, ctx:LiteScriptParser.StrExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#newExpr.
    def visitNewExpr(self, ctx:LiteScriptParser.NewExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#incOpExpr.
    def visitIncOpExpr(self, ctx:LiteScriptParser.IncOpExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#intExpr.
    def visitIntExpr(self, ctx:LiteScriptParser.IntExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#funcExpr.
    def visitFuncExpr(self, ctx:LiteScriptParser.FuncExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#nullExpr.
    def visitNullExpr(self, ctx:LiteScriptParser.NullExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#relOpExpr.
    def visitRelOpExpr(self, ctx:LiteScriptParser.RelOpExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#realExpr.
    def visitRealExpr(self, ctx:LiteScriptParser.RealExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#varConstExpr.
    def visitVarConstExpr(self, ctx:LiteScriptParser.VarConstExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#parensExpr.
    def visitParensExpr(self, ctx:LiteScriptParser.ParensExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#logicOpExpr.
    def visitLogicOpExpr(self, ctx:LiteScriptParser.LogicOpExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#unaryOpExpr.
    def visitUnaryOpExpr(self, ctx:LiteScriptParser.UnaryOpExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#thisMethodExpr.
    def visitThisMethodExpr(self, ctx:LiteScriptParser.ThisMethodExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#mulOpExpr.
    def visitMulOpExpr(self, ctx:LiteScriptParser.MulOpExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#expOpExpr.
    def visitExpOpExpr(self, ctx:LiteScriptParser.ExpOpExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#methodExpr.
    def visitMethodExpr(self, ctx:LiteScriptParser.MethodExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#attrExpr.
    def visitAttrExpr(self, ctx:LiteScriptParser.AttrExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#thisAttrExpr.
    def visitThisAttrExpr(self, ctx:LiteScriptParser.ThisAttrExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#addOpExpr.
    def visitAddOpExpr(self, ctx:LiteScriptParser.AddOpExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#boolExpr.
    def visitBoolExpr(self, ctx:LiteScriptParser.BoolExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by LiteScriptParser#notOpExpr.
    def visitNotOpExpr(self, ctx:LiteScriptParser.NotOpExprContext):
        return self.visitChildren(ctx)



del LiteScriptParser