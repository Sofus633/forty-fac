package ex05;

public interface ActionVisitor<R> {
    R visitDeplacer(Action.Deplacer action);

    R visitRecharger(Action.Recharger action);

    R visitLivrer(Action.Livrer action);
}
