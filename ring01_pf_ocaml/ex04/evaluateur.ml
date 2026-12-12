(* Ring 01 — ex04 : Évaluateur d'Expressions & Environnement *)

type expr =
  | Const of int
  | Var of string
  | Add of expr * expr
  | Sub of expr * expr
  | Mul of expr * expr
  | Div of expr * expr

let eval (_env : (string * int) list) (_e : expr) : int option =
  failwith "TODO"

let simplifier (_e : expr) : expr =
  failwith "TODO"

let vars_libres (_e : expr) : string list =
  failwith "TODO"
