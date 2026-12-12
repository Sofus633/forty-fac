"""Moulinette grader plugin for Ring 00 — Programmation Java 3 (Java 17)."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Dict, List

from grader.types import ExerciseGradeResult, ExerciseSpec, ModuleSpec, TestCaseResult

EXERCISES: List[ExerciseSpec] = [
    ExerciseSpec(
        ex_id="ex00",
        title="Héritage, Classes Abstraites & Interfaces",
        files=[
            "ex00/Point.java",
            "ex00/Redimensionnable.java",
            "ex00/Forme.java",
            "ex00/Cercle.java",
            "ex00/Rectangle.java",
        ],
        points=20,
        is_bonus=False,
        hints=[
            "Point doit être immuable : deplacer(dx, dy) renvoie un nouveau Point.",
            "Validez tous les arguments (null, <= 0, NaN/Infinite) avant de modifier l'état.",
            "Cercle et Rectangle héritent de Forme (qui implémente Redimensionnable).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Généricité, Bornes & Wildcards PECS",
        files=[
            "ex01/Boite.java",
            "ex01/Entrepot.java",
            "ex01/CollectionUtils.java",
        ],
        points=20,
        is_bonus=False,
        hints=[
            "PECS : Producer Extends (? extends T), Consumer Super (? super T).",
            "getBoites() doit renvoyer une vue/copie non modifiable (List.copyOf ou Collections.unmodifiableList).",
            "Boite.compareTo compare par poids croissant avec Double.compare.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Java Moderne : record, sealed interface & Optional",
        files=[
            "ex02/Expression.java",
            "ex02/Evaluateur.java",
        ],
        points=20,
        is_bonus=False,
        hints=[
            "En Java 17, utilisez instanceof avec variable de motif : if (expr instanceof Expression.Const c).",
            "Div par 0.0 (ou valeur non finie) doit renvoyer Optional.empty(), jamais lever ArithmeticException.",
            "Dans simplifier(), simplifiez d'abord récursivement les sous-expressions gauche et droite.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="Exceptions Métier & try-with-resources",
        files=[
            "ex03/TransactionException.java",
            "ex03/SoldeInsuffisantException.java",
            "ex03/JournalSession.java",
            "ex03/CompteBancaire.java",
        ],
        points=20,
        is_bonus=False,
        hints=[
            "TransactionException hérite de Exception (contrôlée) ; SoldeInsuffisantException hérite de RuntimeException (non contrôlée).",
            "Vérifiez toutes les préconditions avant de débiter ou créditer un compte.",
            "Dans transfererAvecJournal, utilisez try (journal) pour garantir la fermeture même en cas d'exception.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Streams, Lambdas & Collectors",
        files=[
            "ex04/Etudiant.java",
            "ex04/AnalyseEtudiants.java",
        ],
        points=20,
        is_bonus=False,
        hints=[
            "Utilisez stream(), filter(), sorted(), map(), flatMap(), distinct(), Collectors.groupingBy/averagingDouble/joining.",
            "En cas d'égalité de moyenne dans majorDePromotion ou nomsAdmisTries, départagez par nom croissant.",
            "Etudiant doit faire une copie défensive de matieres avec List.copyOf.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="BONUS : Robot de Livraison SOLID",
        files=[
            "ex05/Direction.java",
            "ex05/Position.java",
            "ex05/Action.java",
            "ex05/ActionInvalideException.java",
            "ex05/RobotLivraison.java",
        ],
        points=25,
        is_bonus=True,
        hints=[
            "Modèle pur : aucun System.out ni état static partagé dans RobotLivraison.",
            "Une action invalide lève ActionInvalideException sans altérer position, énergie ou colis.",
            "getColisLivres() doit renvoyer une vue/copie non modifiable.",
        ],
    ),
]

_EX_MAP: Dict[str, ExerciseSpec] = {ex.ex_id: ex for ex in EXERCISES}

_FORBIDDEN_GLOBAL = [
    (re.compile(r"\bjava\.lang\.reflect\b"), "Utilisation de la réflexion (java.lang.reflect) interdite"),
    (re.compile(r"\bsetAccessible\s*\("), "Appel à setAccessible interdit"),
    (re.compile(r"\bSystem\.exit\s*\("), "Appel à System.exit interdit"),
    (re.compile(r"\bRuntime\.getRuntime\s*\("), "Appel à Runtime.getRuntime interdit"),
]

_HARNESS_HELPERS = r"""
import java.util.*;
import java.util.function.*;

public class MoulinetteRunner {
    @FunctionalInterface
    interface TestBody {
        void run() throws Throwable;
    }

    static String esc(String s) {
        if (s == null) return "";
        return s.replace("\\", "\\\\").replace("|", "/").replace("\n", "\\n").replace("\r", "");
    }

    static boolean isTodo(Throwable t) {
        Throwable cur = t;
        while (cur != null) {
            if (cur instanceof UnsupportedOperationException) {
                String msg = cur.getMessage();
                if (msg != null && msg.toUpperCase(Locale.ROOT).contains("TODO")) {
                    return true;
                }
            }
            cur = cur.getCause();
        }
        return false;
    }

    static void assertTrue(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    static void assertEquals(Object expected, Object actual, String msg) {
        if (!Objects.equals(expected, actual)) {
            throw new AssertionError(msg + " [expected=" + expected + ", got=" + actual + "]");
        }
    }

    static void assertDoubleEquals(double expected, double actual, double eps, String msg) {
        if (Double.isNaN(actual) || Math.abs(expected - actual) > eps) {
            throw new AssertionError(msg + " [expected=" + expected + ", got=" + actual + "]");
        }
    }

    static <E extends Throwable> E assertThrows(Class<E> cls, TestBody body, String msg) {
        try {
            body.run();
        } catch (Throwable t) {
            if (isTodo(t)) {
                throw (UnsupportedOperationException) t;
            }
            if (cls.isInstance(t)) {
                return cls.cast(t);
            }
            throw new AssertionError(msg + " [expected exception " + cls.getSimpleName() + ", got " + t.getClass().getSimpleName() + ": " + t.getMessage() + "]");
        }
        throw new AssertionError(msg + " [expected exception " + cls.getSimpleName() + ", got no exception]");
    }

    static void runTest(String name, TestBody body) {
        try {
            body.run();
            System.out.println("__TEST__|" + esc(name) + "|OK|||");
        } catch (Throwable t) {
            if (isTodo(t)) {
                System.out.println("__TEST__|" + esc(name) + "|NOT_IMPLEMENTED|||Non implémenté (TODO)");
            } else if (t instanceof AssertionError) {
                System.out.println("__TEST__|" + esc(name) + "|KO|||" + esc(t.getMessage()));
            } else {
                System.out.println("__TEST__|" + esc(name) + "|KO|||" + esc(t.getClass().getSimpleName() + ": " + t.getMessage()));
            }
        }
    }
"""

_TESTS: Dict[str, str] = {
    "ex00": _HARNESS_HELPERS
    + r"""
    public static void main(String[] args) {
        runTest("point_immutability_and_distance", () -> {
            ex00.Point p1 = new ex00.Point(0.0, 0.0);
            ex00.Point p2 = p1.deplacer(3.0, 4.0);
            assertDoubleEquals(0.0, p1.getX(), 1e-9, "p1.x doit rester inchangé");
            assertDoubleEquals(0.0, p1.getY(), 1e-9, "p1.y doit rester inchangé");
            assertDoubleEquals(3.0, p2.getX(), 1e-9, "p2.x attendu 3.0");
            assertDoubleEquals(4.0, p2.getY(), 1e-9, "p2.y attendu 4.0");
            assertDoubleEquals(5.0, p1.distance(p2), 1e-9, "distance (0,0)->(3,4) = 5");
            assertEquals("(3.0,4.0)", p2.toString(), "Point.toString");
            assertThrows(IllegalArgumentException.class, () -> p1.distance(null), "distance(null)");
        });

        runTest("point_equals_hashcode", () -> {
            ex00.Point a = new ex00.Point(1.5, -2.5);
            ex00.Point b = new ex00.Point(1.5, -2.5);
            ex00.Point c = new ex00.Point(1.5, 2.5);
            assertEquals(a, b, "Points égaux");
            assertEquals(a.hashCode(), b.hashCode(), "hashCode cohérent");
            assertTrue(!a.equals(c), "Points différents");
        });

        runTest("cercle_aire_perimetre_redim", () -> {
            ex00.Point o = new ex00.Point(1.0, 2.0);
            ex00.Cercle c = new ex00.Cercle(o, 2.0);
            assertDoubleEquals(Math.PI * 4.0, c.aire(), 1e-9, "aire cercle r=2");
            assertDoubleEquals(Math.PI * 4.0, c.perimetre(), 1e-9, "perimetre cercle r=2");
            c.redimensionner(2.5);
            assertDoubleEquals(5.0, c.getRayon(), 1e-9, "rayon après x2.5");
            c.deplacer(4.0, -1.0);
            assertEquals(new ex00.Point(5.0, 1.0), c.getCentre(), "centre après déplacement");
        });

        runTest("rectangle_aire_perimetre_redim", () -> {
            ex00.Rectangle r = new ex00.Rectangle(new ex00.Point(0, 0), 4.0, 3.0);
            assertDoubleEquals(12.0, r.aire(), 1e-9, "aire rectangle 4x3");
            assertDoubleEquals(14.0, r.perimetre(), 1e-9, "perimetre rectangle 4x3");
            r.redimensionner(0.5);
            assertDoubleEquals(2.0, r.getLargeur(), 1e-9, "largeur après x0.5");
            assertDoubleEquals(1.5, r.getHauteur(), 1e-9, "hauteur après x0.5");
        });

        runTest("polymorphism_forme_redimensionnable", () -> {
            List<ex00.Forme> formes = List.of(
                new ex00.Cercle(new ex00.Point(0, 0), 1.0),
                new ex00.Rectangle(new ex00.Point(0, 0), 2.0, 3.0)
            );
            for (ex00.Redimensionnable red : formes) {
                red.redimensionner(2.0);
            }
            assertDoubleEquals(Math.PI * 4.0, formes.get(0).aire(), 1e-9, "aire cercle x2");
            assertDoubleEquals(24.0, formes.get(1).aire(), 1e-9, "aire rectangle x2");
        });

        runTest("defensive_validation", () -> {
            ex00.Point o = new ex00.Point(0, 0);
            assertThrows(IllegalArgumentException.class, () -> new ex00.Cercle(null, 1.0), "centre null");
            assertThrows(IllegalArgumentException.class, () -> new ex00.Cercle(o, 0.0), "rayon 0");
            assertThrows(IllegalArgumentException.class, () -> new ex00.Cercle(o, -3.0), "rayon négatif");
            assertThrows(IllegalArgumentException.class, () -> new ex00.Cercle(o, Double.NaN), "rayon NaN");
            assertThrows(IllegalArgumentException.class, () -> new ex00.Rectangle(o, -1.0, 2.0), "largeur négative");
            assertThrows(IllegalArgumentException.class, () -> new ex00.Rectangle(o, 1.0, 0.0), "hauteur 0");
            ex00.Cercle c = new ex00.Cercle(o, 3.0);
            assertThrows(IllegalArgumentException.class, () -> c.redimensionner(0.0), "facteur 0");
            assertDoubleEquals(3.0, c.getRayon(), 1e-9, "rayon inchangé après erreur");
        });

        runTest("cercle_rectangle_equals_hashcode", () -> {
            ex00.Cercle c1 = new ex00.Cercle(new ex00.Point(1, 2), 3.0);
            ex00.Cercle c2 = new ex00.Cercle(new ex00.Point(1, 2), 3.0);
            assertEquals(c1, c2, "Cercles égaux");
            assertEquals(c1.hashCode(), c2.hashCode(), "hashCode cercles");
            ex00.Rectangle r1 = new ex00.Rectangle(new ex00.Point(0, 0), 2.0, 4.0);
            ex00.Rectangle r2 = new ex00.Rectangle(new ex00.Point(0, 0), 2.0, 4.0);
            assertEquals(r1, r2, "Rectangles égaux");
            assertEquals(r1.hashCode(), r2.hashCode(), "hashCode rectangles");
        });
    }
}
""",
    "ex01": _HARNESS_HELPERS
    + r"""
    public static void main(String[] args) {
        runTest("boite_creation_and_compare", () -> {
            ex01.Boite<String> b1 = new ex01.Boite<>("Pommes", 2.5);
            ex01.Boite<String> b2 = new ex01.Boite<>("Pommes", 1.8);
            assertEquals("Pommes", b1.getContenu(), "contenu");
            assertDoubleEquals(2.5, b1.getPoids(), 1e-9, "poids");
            assertTrue(b2.compareTo(b1) < 0, "1.8 < 2.5");
            assertTrue(b1.compareTo(b2) > 0, "2.5 > 1.8");
            assertEquals(0, b1.compareTo(new ex01.Boite<>("Poires", 2.5)), "poids égaux");
            assertThrows(IllegalArgumentException.class, () -> new ex01.Boite<>(null, 1.0), "contenu null");
            assertThrows(IllegalArgumentException.class, () -> new ex01.Boite<>("X", 0.0), "poids 0");
            assertThrows(IllegalArgumentException.class, () -> b1.compareTo(null), "compareTo(null)");
        });

        runTest("entrepot_basic_and_encapsulation", () -> {
            ex01.Entrepot<String> e = new ex01.Entrepot<>();
            assertDoubleEquals(0.0, e.poidsTotal(), 1e-9, "entrepôt vide");
            assertTrue(e.boitePlusLourde().isEmpty(), "boitePlusLourde vide");
            e.ajouterBoite(new ex01.Boite<>("Pommes", 2.5));
            e.ajouterBoite(new ex01.Boite<>("Pommes", 1.8));
            e.ajouterBoite(new ex01.Boite<>("Bananes", 3.0));
            assertDoubleEquals(7.3, e.poidsTotal(), 1e-9, "poidsTotal");
            assertEquals(3.0, e.boitePlusLourde().orElseThrow().getPoids(), "boitePlusLourde");
            assertThrows(UnsupportedOperationException.class, () -> e.getBoites().add(new ex01.Boite<>("X", 1.0)), "getBoites non modifiable");
            assertThrows(IllegalArgumentException.class, () -> e.ajouterBoite(null), "ajouterBoite(null)");
        });

        runTest("entrepot_regrouper_et_trier", () -> {
            ex01.Entrepot<String> e = new ex01.Entrepot<>();
            e.ajouterBoite(new ex01.Boite<>("Pommes", 2.5));
            e.ajouterBoite(new ex01.Boite<>("Pommes", 1.2));
            e.ajouterBoite(new ex01.Boite<>("Bananes", 3.0));
            Map<String, List<ex01.Boite<String>>> groupes = e.regrouperParContenu();
            assertEquals(2, groupes.size(), "2 groupes");
            assertEquals(2, groupes.get("Pommes").size(), "2 boîtes Pommes");
            List<ex01.Boite<String>> pommes = new ArrayList<>(groupes.get("Pommes"));
            e.trierParPoids(pommes);
            assertDoubleEquals(1.2, pommes.get(0).getPoids(), 1e-9, "tri poids[0]");
            assertDoubleEquals(2.5, pommes.get(1).getPoids(), 1e-9, "tri poids[1]");
            assertThrows(IllegalArgumentException.class, () -> e.trierParPoids(null), "trierParPoids(null)");
        });

        runTest("pecs_copier_subtypes", () -> {
            List<Integer> src = List.of(1, 2, 3);
            List<Number> dst = new ArrayList<>();
            ex01.CollectionUtils.copier(src, dst);
            assertEquals(List.of(1, 2, 3), dst, "copier Integer -> Number");
            List<Object> objs = new ArrayList<>();
            ex01.CollectionUtils.<Number>copier(src, objs);
            assertEquals(3, objs.size(), "copier Integer -> Object");
            assertThrows(IllegalArgumentException.class, () -> ex01.CollectionUtils.copier(null, dst), "source null");
            assertThrows(IllegalArgumentException.class, () -> ex01.CollectionUtils.copier(src, null), "dest null");
        });

        runTest("pecs_maximum", () -> {
            assertTrue(ex01.CollectionUtils.<Integer>maximum(List.of()).isEmpty(), "maximum vide");
            assertEquals(Optional.of(9), ex01.CollectionUtils.maximum(List.of(3, 9, 1, 9, 4)), "maximum ints");
            assertEquals(Optional.of("z"), ex01.CollectionUtils.maximum(List.of("a", "z", "m")), "maximum strings");
            assertThrows(IllegalArgumentException.class, () -> ex01.CollectionUtils.maximum(null), "maximum(null)");
        });

        runTest("pecs_filtrer", () -> {
            List<Integer> nums = List.of(1, 2, 3, 4, 5, 6);
            Predicate<Number> gt3 = n -> n.doubleValue() > 3.0;
            List<Integer> res = ex01.CollectionUtils.filtrer(nums, gt3);
            assertEquals(List.of(4, 5, 6), res, "filtrer avec Predicate<Number>");
            assertThrows(IllegalArgumentException.class, () -> ex01.CollectionUtils.filtrer(null, gt3), "source null");
            assertThrows(IllegalArgumentException.class, () -> ex01.CollectionUtils.filtrer(nums, null), "predicat null");
        });
    }
}
""",
    "ex02": _HARNESS_HELPERS
    + r"""
    public static void main(String[] args) {
        runTest("eval_const_and_ops", () -> {
            ex02.Expression expr = new ex02.Expression.Add(
                new ex02.Expression.Mul(new ex02.Expression.Const(3.0), new ex02.Expression.Const(4.0)),
                new ex02.Expression.Div(new ex02.Expression.Const(10.0), new ex02.Expression.Const(2.0))
            );
            Optional<Double> res = ex02.Evaluateur.eval(expr);
            assertTrue(res.isPresent(), "eval doit réussir");
            assertDoubleEquals(17.0, res.get(), 1e-9, "(3*4)+(10/2)=17");
        });

        runTest("eval_div_by_zero_returns_empty", () -> {
            ex02.Expression div0 = new ex02.Expression.Div(
                new ex02.Expression.Const(5.0),
                new ex02.Expression.Const(0.0)
            );
            assertTrue(ex02.Evaluateur.eval(div0).isEmpty(), "division par 0 -> empty");
            ex02.Expression nested = new ex02.Expression.Add(new ex02.Expression.Const(1.0), div0);
            assertTrue(ex02.Evaluateur.eval(nested).isEmpty(), "propagation empty dans Add");
            assertTrue(ex02.Evaluateur.eval(new ex02.Expression.Const(Double.NaN)).isEmpty(), "NaN -> empty");
        });

        runTest("record_null_guards", () -> {
            ex02.Expression c = new ex02.Expression.Const(1.0);
            assertThrows(IllegalArgumentException.class, () -> new ex02.Expression.Add(null, c), "Add null");
            assertThrows(IllegalArgumentException.class, () -> new ex02.Expression.Mul(c, null), "Mul null");
            assertThrows(IllegalArgumentException.class, () -> new ex02.Expression.Div(null, null), "Div null");
            assertThrows(IllegalArgumentException.class, () -> ex02.Evaluateur.eval(null), "eval null");
            assertThrows(IllegalArgumentException.class, () -> ex02.Evaluateur.profondeur(null), "profondeur null");
            assertThrows(IllegalArgumentException.class, () -> ex02.Evaluateur.formater(null), "formater null");
            assertThrows(IllegalArgumentException.class, () -> ex02.Evaluateur.simplifier(null), "simplifier null");
        });

        runTest("profondeur_test", () -> {
            ex02.Expression c = new ex02.Expression.Const(2.0);
            assertEquals(0, ex02.Evaluateur.profondeur(c), "profondeur Const = 0");
            ex02.Expression e = new ex02.Expression.Add(
                c,
                new ex02.Expression.Mul(c, new ex02.Expression.Div(c, c))
            );
            assertEquals(3, ex02.Evaluateur.profondeur(e), "profondeur arbre = 3");
        });

        runTest("formater_test", () -> {
            ex02.Expression e = new ex02.Expression.Add(
                new ex02.Expression.Const(2.0),
                new ex02.Expression.Mul(new ex02.Expression.Const(3.0), new ex02.Expression.Const(4.0))
            );
            assertEquals("(2.0 + (3.0 * 4.0))", ex02.Evaluateur.formater(e), "formatage parenthésé");
        });

        runTest("simplifier_identities", () -> {
            ex02.Expression x = new ex02.Expression.Const(7.0);
            ex02.Expression z = new ex02.Expression.Const(0.0);
            ex02.Expression one = new ex02.Expression.Const(1.0);
            assertEquals(x, ex02.Evaluateur.simplifier(new ex02.Expression.Add(x, z)), "x + 0 -> x");
            assertEquals(x, ex02.Evaluateur.simplifier(new ex02.Expression.Add(z, x)), "0 + x -> x");
            assertEquals(x, ex02.Evaluateur.simplifier(new ex02.Expression.Mul(x, one)), "x * 1 -> x");
            assertEquals(z, ex02.Evaluateur.simplifier(new ex02.Expression.Mul(x, z)), "x * 0 -> 0");
            assertEquals(x, ex02.Evaluateur.simplifier(new ex02.Expression.Div(x, one)), "x / 1 -> x");
            ex02.Expression nested = new ex02.Expression.Add(
                new ex02.Expression.Mul(x, one),
                new ex02.Expression.Mul(new ex02.Expression.Const(99.0), z)
            );
            assertEquals(x, ex02.Evaluateur.simplifier(nested), "simplification récursive");
        });
    }
}
""",
    "ex03": _HARNESS_HELPERS
    + r"""
    public static void main(String[] args) {
        runTest("exception_hierarchy", () -> {
            assertTrue(Exception.class.isAssignableFrom(ex03.TransactionException.class), "TransactionException extends Exception");
            assertTrue(!RuntimeException.class.isAssignableFrom(ex03.TransactionException.class), "TransactionException doit être contrôlée");
            assertTrue(RuntimeException.class.isAssignableFrom(ex03.SoldeInsuffisantException.class), "SoldeInsuffisantException non contrôlée");
            ex03.SoldeInsuffisantException sie = new ex03.SoldeInsuffisantException(50.0, 80.0);
            assertDoubleEquals(50.0, sie.getSoldeActuel(), 1e-9, "soldeActuel");
            assertDoubleEquals(80.0, sie.getMontantDemande(), 1e-9, "montantDemande");
        });

        runTest("compte_deposer_retirer_validation", () -> {
            assertThrows(IllegalArgumentException.class, () -> new ex03.CompteBancaire(" ", 10.0), "titulaire blank");
            assertThrows(IllegalArgumentException.class, () -> new ex03.CompteBancaire("Alice", -1.0), "solde initial négatif");
            ex03.CompteBancaire c = new ex03.CompteBancaire("Alice", 100.0);
            c.deposer(50.0);
            assertDoubleEquals(150.0, c.getSolde(), 1e-9, "solde après dépôt");
            c.retirer(40.0);
            assertDoubleEquals(110.0, c.getSolde(), 1e-9, "solde après retrait");
            assertThrows(IllegalArgumentException.class, () -> c.deposer(0.0), "dépôt 0");
            assertThrows(IllegalArgumentException.class, () -> c.retirer(-5.0), "retrait négatif");
        });

        runTest("retirer_solde_insuffisant_atomique", () -> {
            ex03.CompteBancaire c = new ex03.CompteBancaire("Bob", 30.0);
            ex03.SoldeInsuffisantException ex = assertThrows(
                ex03.SoldeInsuffisantException.class,
                () -> c.retirer(50.0),
                "retrait > solde"
            );
            assertDoubleEquals(30.0, c.getSolde(), 1e-9, "solde inchangé");
            assertDoubleEquals(30.0, ex.getSoldeActuel(), 1e-9, "ex.soldeActuel");
            assertDoubleEquals(50.0, ex.getMontantDemande(), 1e-9, "ex.montantDemande");
        });

        runTest("journal_session_lifecycle", () -> {
            ex03.JournalSession j = new ex03.JournalSession();
            assertTrue(j.estOuverte(), "ouverte au départ");
            j.enregistrer("INIT");
            assertEquals(List.of("INIT"), j.getEntrees(), "entrees");
            assertThrows(IllegalArgumentException.class, () -> j.enregistrer("  "), "message blank");
            assertThrows(UnsupportedOperationException.class, () -> j.getEntrees().add("HACK"), "getEntrees non modifiable");
            j.close();
            j.close();
            assertTrue(!j.estOuverte(), "fermée après close");
            assertThrows(IllegalStateException.class, () -> j.enregistrer("AFTER"), "enregistrer après close");
        });

        runTest("transferer_vers_success_and_errors", () -> {
            ex03.CompteBancaire a = new ex03.CompteBancaire("Alice", 100.0);
            ex03.CompteBancaire b = new ex03.CompteBancaire("Bob", 20.0);
            a.transfererVers(b, 40.0);
            assertDoubleEquals(60.0, a.getSolde(), 1e-9, "Alice=60");
            assertDoubleEquals(60.0, b.getSolde(), 1e-9, "Bob=60");
            assertThrows(ex03.TransactionException.class, () -> a.transfererVers(null, 10.0), "dest null");
            assertThrows(ex03.TransactionException.class, () -> a.transfererVers(a, 10.0), "auto-transfert");
            assertThrows(ex03.TransactionException.class, () -> a.transfererVers(b, -10.0), "montant négatif");
            assertThrows(ex03.SoldeInsuffisantException.class, () -> a.transfererVers(b, 500.0), "solde insuffisant");
            assertDoubleEquals(60.0, a.getSolde(), 1e-9, "Alice inchangé après échec");
            assertDoubleEquals(60.0, b.getSolde(), 1e-9, "Bob inchangé après échec");
        });

        runTest("transferer_avec_journal_try_with_resources", () -> {
            ex03.CompteBancaire a = new ex03.CompteBancaire("Alice", 100.0);
            ex03.CompteBancaire b = new ex03.CompteBancaire("Bob", 0.0);
            ex03.JournalSession jOk = new ex03.JournalSession();
            ex03.CompteBancaire.transfererAvecJournal(a, b, 25.0, jOk);
            assertTrue(!jOk.estOuverte(), "journal fermé après succès");
            assertEquals(List.of("DEBUT", "SUCCES"), jOk.getEntrees(), "entrées succès");

            ex03.JournalSession jFail = new ex03.JournalSession();
            assertThrows(
                ex03.SoldeInsuffisantException.class,
                () -> ex03.CompteBancaire.transfererAvecJournal(a, b, 999.0, jFail),
                "échec solde insuffisant"
            );
            assertTrue(!jFail.estOuverte(), "journal fermé même après exception");
            assertEquals(List.of("DEBUT"), jFail.getEntrees(), "seul DEBUT enregistré");
        });
    }
}
""",
    "ex04": _HARNESS_HELPERS
    + r"""
    static List<ex04.Etudiant> samplePromo() {
        return List.of(
            new ex04.Etudiant("Charlie", "G1", 15.0, List.of("Java", "OCaml")),
            new ex04.Etudiant("Alice", "G1", 15.0, List.of("Java", "Graphes")),
            new ex04.Etudiant("Bob", "G2", 8.5, List.of("Reseaux", "Java")),
            new ex04.Etudiant("Diana", "G2", 12.0, List.of("Proba", "OCaml")),
            new ex04.Etudiant("Eve", "G1", 10.0, List.of("CCC"))
        );
    }

    public static void main(String[] args) {
        runTest("etudiant_validation_and_immutability", () -> {
            List<String> src = new ArrayList<>(List.of("Java"));
            ex04.Etudiant e = new ex04.Etudiant("Ada", "G1", 18.0, src);
            src.add("HACK");
            assertEquals(List.of("Java"), e.matieres(), "copie défensive matieres");
            assertThrows(IllegalArgumentException.class, () -> new ex04.Etudiant(" ", "G1", 10.0, List.of()), "nom blank");
            assertThrows(IllegalArgumentException.class, () -> new ex04.Etudiant("Ada", "G1", 21.0, List.of()), "moyenne > 20");
            assertThrows(IllegalArgumentException.class, () -> new ex04.Etudiant("Ada", "G1", -0.1, List.of()), "moyenne < 0");
            assertThrows(IllegalArgumentException.class, () -> new ex04.Etudiant("Ada", "G1", 10.0, null), "matieres null");
        });

        runTest("noms_admis_tries", () -> {
            List<ex04.Etudiant> promo = samplePromo();
            List<String> admis = ex04.AnalyseEtudiants.nomsAdmisTries(promo);
            assertEquals(List.of("Alice", "Charlie", "Diana", "Eve"), admis, "ordre moyenne desc puis nom asc");
            assertEquals(List.of(), ex04.AnalyseEtudiants.nomsAdmisTries(List.of()), "liste vide");
        });

        runTest("regrouper_et_moyenne_par_groupe", () -> {
            List<ex04.Etudiant> promo = samplePromo();
            Map<String, List<ex04.Etudiant>> g = ex04.AnalyseEtudiants.regrouperParGroupe(promo);
            assertEquals(3, g.get("G1").size(), "G1 taille 3");
            assertEquals(2, g.get("G2").size(), "G2 taille 2");
            Map<String, Double> moy = ex04.AnalyseEtudiants.moyenneParGroupe(promo);
            assertDoubleEquals((15.0 + 15.0 + 10.0) / 3.0, moy.get("G1"), 1e-9, "moyenne G1");
            assertDoubleEquals((8.5 + 12.0) / 2.0, moy.get("G2"), 1e-9, "moyenne G2");
        });

        runTest("major_de_promotion", () -> {
            List<ex04.Etudiant> promo = samplePromo();
            Optional<ex04.Etudiant> major = ex04.AnalyseEtudiants.majorDePromotion(promo);
            assertTrue(major.isPresent(), "major présent");
            assertEquals("Alice", major.get().nom(), "Alice gagne à égalité avec Charlie");
            assertTrue(ex04.AnalyseEtudiants.majorDePromotion(List.of()).isEmpty(), "promo vide");
        });

        runTest("matieres_uniques_triees", () -> {
            List<ex04.Etudiant> promo = samplePromo();
            List<String> mat = ex04.AnalyseEtudiants.matieresUniquesTriees(promo);
            assertEquals(List.of("CCC", "Graphes", "Java", "OCaml", "Proba", "Reseaux"), mat, "flatMap distinct sorted");
        });

        runTest("resume_admis_and_null_guards", () -> {
            List<ex04.Etudiant> promo = samplePromo();
            assertEquals("Alice, Charlie, Diana, Eve", ex04.AnalyseEtudiants.resumeAdmis(promo), "resumeAdmis");
            assertEquals("", ex04.AnalyseEtudiants.resumeAdmis(List.of()), "resumeAdmis vide");
            assertThrows(IllegalArgumentException.class, () -> ex04.AnalyseEtudiants.nomsAdmisTries(null), "null");
            assertThrows(IllegalArgumentException.class, () -> ex04.AnalyseEtudiants.regrouperParGroupe(null), "null");
            assertThrows(IllegalArgumentException.class, () -> ex04.AnalyseEtudiants.moyenneParGroupe(null), "null");
            assertThrows(IllegalArgumentException.class, () -> ex04.AnalyseEtudiants.majorDePromotion(null), "null");
            assertThrows(IllegalArgumentException.class, () -> ex04.AnalyseEtudiants.matieresUniquesTriees(null), "null");
            assertThrows(IllegalArgumentException.class, () -> ex04.AnalyseEtudiants.resumeAdmis(null), "null");
        });
    }
}
""",
    "ex05": _HARNESS_HELPERS
    + r"""
    public static void main(String[] args) {
        runTest("direction_and_position", () -> {
            assertEquals(-1, ex05.Direction.NORD.dLigne(), "NORD dLigne");
            assertEquals(1, ex05.Direction.EST.dColonne(), "EST dColonne");
            ex05.Position p = new ex05.Position(2, 3);
            assertEquals(new ex05.Position(1, 3), p.deplacer(ex05.Direction.NORD), "deplacer NORD");
            assertEquals(new ex05.Position(2, 4), p.deplacer(ex05.Direction.EST), "deplacer EST");
            assertThrows(IllegalArgumentException.class, () -> p.deplacer(null), "dir null");
        });

        runTest("robot_constructor_validation", () -> {
            ex05.Position p0 = new ex05.Position(0, 0);
            assertThrows(IllegalArgumentException.class, () -> new ex05.RobotLivraison(null, 10, 5, 5, 5), "depart null");
            assertThrows(IllegalArgumentException.class, () -> new ex05.RobotLivraison(new ex05.Position(5, 0), 10, 5, 5, 5), "hors grille");
            assertThrows(IllegalArgumentException.class, () -> new ex05.RobotLivraison(p0, 0, 0, 5, 5), "energieMax <= 0");
            assertThrows(IllegalArgumentException.class, () -> new ex05.RobotLivraison(p0, 5, 6, 5, 5), "energieInitiale > max");
        });

        runTest("robot_deplacer_recharger_livrer", () -> {
            ex05.RobotLivraison r = new ex05.RobotLivraison(new ex05.Position(0, 0), 5, 4, 3, 3);
            r.executer(new ex05.Action.Deplacer(ex05.Direction.SUD));
            r.executer(new ex05.Action.Deplacer(ex05.Direction.EST));
            assertEquals(new ex05.Position(1, 1), r.getPosition(), "position (1,1)");
            assertEquals(2, r.getEnergie(), "énergie = 2");
            r.executer(new ex05.Action.Livrer("C-20"));
            assertEquals(0, r.getEnergie(), "énergie = 0 après livraison");
            r.executer(new ex05.Action.Recharger(10));
            assertEquals(5, r.getEnergie(), "énergie plafonnée à energieMax");
            r.executer(new ex05.Action.Livrer("C-05"));
            assertEquals(List.of("C-05", "C-20"), r.colisLivresTries(), "colisLivresTries");
        });

        runTest("robot_invalid_actions_atomic", () -> {
            ex05.RobotLivraison r = new ex05.RobotLivraison(new ex05.Position(0, 0), 5, 1, 2, 2);
            assertThrows(ex05.ActionInvalideException.class, () -> r.executer(null), "action null");
            assertThrows(ex05.ActionInvalideException.class, () -> r.executer(new ex05.Action.Deplacer(ex05.Direction.NORD)), "hors grille");
            assertEquals(new ex05.Position(0, 0), r.getPosition(), "position inchangée");
            assertEquals(1, r.getEnergie(), "énergie inchangée");
            assertThrows(ex05.ActionInvalideException.class, () -> r.executer(new ex05.Action.Livrer("C1")), "énergie < 2");
            assertThrows(ex05.ActionInvalideException.class, () -> r.executer(new ex05.Action.Recharger(0)), "recharge <= 0");
            r.executer(new ex05.Action.Recharger(4));
            r.executer(new ex05.Action.Livrer("C1"));
            assertThrows(ex05.ActionInvalideException.class, () -> r.executer(new ex05.Action.Livrer("C1")), "colis déjà livré");
            assertEquals(3, r.getEnergie(), "énergie inchangée sur doublon");
        });

        runTest("robot_executer_toutes_and_isolation", () -> {
            ex05.RobotLivraison r1 = new ex05.RobotLivraison(new ex05.Position(0, 0), 10, 10, 4, 4);
            ex05.RobotLivraison r2 = new ex05.RobotLivraison(new ex05.Position(0, 0), 10, 10, 4, 4);
            int n = r1.executerToutes(List.of(
                new ex05.Action.Deplacer(ex05.Direction.EST),
                new ex05.Action.Livrer("B"),
                new ex05.Action.Livrer("A")
            ));
            assertEquals(3, n, "3 actions exécutées");
            assertEquals(new ex05.Position(0, 0), r2.getPosition(), "pas d'état static partagé");
            assertEquals(List.of(), r2.getColisLivres(), "colis r2 vide");
            assertThrows(UnsupportedOperationException.class, () -> r1.getColisLivres().add("X"), "getColisLivres non modifiable");
        });
    }
}
""",
}


def _check_static_rules(ex_dir: Path, ex_id: str, files: List[str]) -> str | None:
    """Return an error string if a forbidden pattern is detected, else None."""
    all_src = {}
    for rel in files:
        fpath = ex_dir / rel
        text = fpath.read_text(encoding="utf-8", errors="replace")
        all_src[rel] = text
        for pat, msg in _FORBIDDEN_GLOBAL:
            if pat.search(text):
                return f"{rel}: {msg}"

    if ex_id == "ex04":
        analyse = all_src.get("ex04/AnalyseEtudiants.java", "")
        if 'UnsupportedOperationException("TODO")' not in analyse and ".stream(" not in analyse:
            return "ex04/AnalyseEtudiants.java: Vous devez utiliser l'API Java Streams (.stream())."

    if ex_id == "ex05":
        robot = all_src.get("ex05/RobotLivraison.java", "")
        if re.search(r"\bSystem\.(out|err)\b", robot):
            return "ex05/RobotLivraison.java: Le modèle ne doit pas afficher sur System.out/System.err (anti-pattern MVC)."

    return None


def grade_exercise(project_root: str, ex_id: str) -> ExerciseGradeResult:
    """Compile and run Moulinette tests for a Ring 00 Java 3 exercise."""
    t0 = time.monotonic()
    spec = _EX_MAP.get(ex_id)
    if spec is None:
        return ExerciseGradeResult(
            ex_id=ex_id,
            title=ex_id,
            status="CRASH",
            score=0,
            max_score=0,
            trace=f"Exercice inconnu : {ex_id}",
        )

    if shutil.which("javac") is None or shutil.which("java") is None:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="MISSING_TOOLCHAIN",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            trace="JDK introuvable (javac / java requis, OpenJDK 17+).",
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    module_dir = Path(project_root) / "ring00_java3"
    missing = [rel for rel in spec.files if not (module_dir / rel).is_file()]
    if missing:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="MISSING_FILE",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            trace="Fichier(s) manquant(s) : " + ", ".join(missing),
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    forbidden_err = _check_static_rules(module_dir, ex_id, spec.files)
    if forbidden_err:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="FORBIDDEN",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            trace=forbidden_err,
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    with tempfile.TemporaryDirectory(prefix=f"moulinette_java3_{ex_id}_") as tmp:
        tmp_path = Path(tmp)
        out_dir = tmp_path / "out"
        out_dir.mkdir()

        java_sources: List[str] = []
        for rel in spec.files:
            dst = tmp_path / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(module_dir / rel, dst)
            java_sources.append(str(dst))

        runner_path = tmp_path / "MoulinetteRunner.java"
        runner_path.write_text(_TESTS[ex_id], encoding="utf-8")
        java_sources.append(str(runner_path))

        compile_cmd = ["javac", "-encoding", "UTF-8", "-Xlint:all", "-d", str(out_dir)] + java_sources
        try:
            comp = subprocess.run(
                compile_cmd,
                capture_output=True,
                text=True,
                timeout=15,
            )
        except subprocess.TimeoutExpired:
            return ExerciseGradeResult(
                ex_id=spec.ex_id,
                title=spec.title,
                status="TIMEOUT",
                score=0,
                max_score=spec.points,
                is_bonus=spec.is_bonus,
                trace="Timeout lors de la compilation javac.",
                duration_ms=int((time.monotonic() - t0) * 1000),
            )

        if comp.returncode != 0:
            return ExerciseGradeResult(
                ex_id=spec.ex_id,
                title=spec.title,
                status="COMPILE_ERROR",
                score=0,
                max_score=spec.points,
                is_bonus=spec.is_bonus,
                trace=(comp.stderr or comp.stdout).strip(),
                duration_ms=int((time.monotonic() - t0) * 1000),
            )

        try:
            run = subprocess.run(
                ["java", "-cp", str(out_dir), "MoulinetteRunner"],
                capture_output=True,
                text=True,
                timeout=10,
            )
        except subprocess.TimeoutExpired:
            return ExerciseGradeResult(
                ex_id=spec.ex_id,
                title=spec.title,
                status="TIMEOUT",
                score=0,
                max_score=spec.points,
                is_bonus=spec.is_bonus,
                trace="Timeout (10s) lors de l'exécution des tests Java.",
                duration_ms=int((time.monotonic() - t0) * 1000),
            )

    tests: List[TestCaseResult] = []
    for line in run.stdout.splitlines():
        if not line.startswith("__TEST__|"):
            continue
        parts = line.split("|", 5)
        if len(parts) < 6:
            continue
        _, name, status, expected, got, msg = parts
        tests.append(
            TestCaseResult(
                name=name,
                passed=(status == "OK"),
                status=status,
                message=msg,
                expected=expected,
                got=got,
            )
        )

    duration_ms = int((time.monotonic() - t0) * 1000)

    if not tests:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="CRASH",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            trace=(run.stderr or run.stdout or "Aucun résultat de test produit.").strip(),
            duration_ms=duration_ms,
        )

    if all(t.passed for t in tests):
        overall = "OK"
        score = spec.points
    elif any(t.status == "NOT_IMPLEMENTED" for t in tests) and not any(t.status == "KO" for t in tests):
        overall = "NOT_IMPLEMENTED"
        score = 0
    else:
        overall = "KO"
        score = 0

    trace_lines = []
    for t in tests:
        if not t.passed:
            trace_lines.append(f"[{t.status}] {t.name}: {t.message}")
    if run.stderr.strip():
        trace_lines.append("stderr:\n" + run.stderr.strip())

    return ExerciseGradeResult(
        ex_id=spec.ex_id,
        title=spec.title,
        status=overall,
        score=score,
        max_score=spec.points,
        is_bonus=spec.is_bonus,
        tests=tests,
        trace="\n".join(trace_lines),
        duration_ms=duration_ms,
    )


def get_module_spec() -> ModuleSpec:
    """Return the ModuleSpec for Ring 00 — Programmation Java 3."""
    return ModuleSpec(
        module_id="ring00_java3",
        ring=0,
        name="Programmation Java 3",
        course_ref="fac_cmtm/Programmation_Java_3",
        language="Java 17",
        directory="ring00_java3",
        xp=1000,
        prerequisites=[],
        description=(
            "Maîtrise de Java 17 (POO, généricité & wildcards PECS, records/sealed/Optional, "
            "exceptions métier & try-with-resources, Streams & Collectors, conception SOLID)."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
