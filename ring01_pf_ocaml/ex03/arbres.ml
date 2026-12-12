(* Ring 01 — ex03 : Types Algébriques, option & Arbres Binaires *)

type 'a arbre =
  | Vide
  | Noeud of 'a * 'a arbre * 'a arbre

let taille (_a : 'a arbre) : int =
  failwith "TODO"

let hauteur (_a : 'a arbre) : int =
  failwith "TODO"

let parcours_infixe (_a : 'a arbre) : 'a list =
  failwith "TODO"

let est_abr (_a : int arbre) : bool =
  failwith "TODO"

let inserer_abr (_x : int) (_a : int arbre) : int arbre =
  failwith "TODO"

let map_arbre (_f : 'a -> 'b) (_a : 'a arbre) : 'b arbre =
  failwith "TODO"
