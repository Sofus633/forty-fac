package ex02;

@FunctionalInterface
public interface RegleExpression {
    boolean estValide(Expression expr);
}
