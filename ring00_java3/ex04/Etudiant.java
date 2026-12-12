package ex04;

import java.util.List;

public record Etudiant(String nom, String groupe, double moyenne, List<String> matieres) {
    public Etudiant {
        throw new UnsupportedOperationException("TODO");
    }
}
