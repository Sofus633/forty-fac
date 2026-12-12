(* Ring 01 - ex03 : Polymorphisme parametrique & combinatoires (CM3 slide 8) *)

let id (_x : 'a) : 'a =
  failwith "TODO"

let app (_f : 'a -> 'b) (_x : 'a) : 'b =
  failwith "TODO"

let apply (_x : 'a) (_f : 'a -> 'b) : 'b =
  failwith "TODO"

let app2 (_f : 'a -> 'b) (_g : 'b -> 'c) (_x : 'a) : 'c =
  failwith "TODO"

let const (_x : 'a) (_y : 'b) : 'a =
  failwith "TODO"

let flip (_f : 'a -> 'b -> 'c) (_y : 'b) (_x : 'a) : 'c =
  failwith "TODO"

let compose (_f : 'b -> 'c) (_g : 'a -> 'b) (_x : 'a) : 'c =
  failwith "TODO"

let deux_fois (_f : 'a -> 'a) (_x : 'a) : 'a =
  failwith "TODO"
