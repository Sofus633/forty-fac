package ex05;

public class ActionInvalideException extends Exception {
    private static final long serialVersionUID = 1L;

    public ActionInvalideException(String message) {
        super(message);
        throw new UnsupportedOperationException("TODO");
    }
}
