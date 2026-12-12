(* Ring 01 — ex05 (BONUS) : Modules, Signatures & File Fonctionnelle *)

module type FILE = sig
  type 'a t
  val vide : 'a t
  val est_vide : 'a t -> bool
  val taille : 'a t -> int
  val enfiler : 'a -> 'a t -> 'a t
  val tete : 'a t -> 'a option
  val defiler : 'a t -> ('a * 'a t) option
  val vers_liste : 'a t -> 'a list
end

module FileDeuxListes : FILE = struct
  type 'a t = 'a list * 'a list

  let vide : 'a t = ([], [])

  let est_vide (_q : 'a t) : bool =
    failwith "TODO"

  let taille (_q : 'a t) : int =
    failwith "TODO"

  let enfiler (_x : 'a) (_q : 'a t) : 'a t =
    failwith "TODO"

  let tete (_q : 'a t) : 'a option =
    failwith "TODO"

  let defiler (_q : 'a t) : ('a * 'a t) option =
    failwith "TODO"

  let vers_liste (_q : 'a t) : 'a list =
    failwith "TODO"
end
