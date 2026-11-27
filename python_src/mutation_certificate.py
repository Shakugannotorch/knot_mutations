import spherogram, ast


class MutationCertificate:

    def __init__(self, cert_dict):
        self.src = cert_dict["src"]
        self.dst = cert_dict["dst"]
        tangle_bdry = self.tangle_bdry = ast.literal_eval(cert_dict["tangle_bdry"])
        self.mut_type = ast.literal_eval(cert_dict["mut_type"])

        self.tangle = spherogram.Tangle(
            2, ast.literal_eval(cert_dict["tangle"]), conv_bdry(tangle_bdry)
        )
        self.tangle_cmpl = spherogram.Tangle(
            2, ast.literal_eval(cert_dict["tangle_cmpl"]), conv_bdry(tangle_bdry, False)
        )

    def __repr__(self):
        return f"Mutation cert from {self.src} to {self.dst} with {len(self.tangle.crossings)} + {len(self.tangle_cmpl.crossings)} crossings"

    def knots(self):
        """
        Recreate knots from this certificate.
        """

        src_K = (self.tangle * self.tangle_cmpl).denominator_closure()

        mT = perform_mutation(self.tangle, mut_type=self.mut_type)
        dst_K = (mT * self.tangle_cmpl).denominator_closure()

        return {self.src: src_K, self.dst: dst_K}


def conv_bdry(org_bdry, interior=True):
    if isinstance(org_bdry, str):
        org_bdry = eval(org_bdry)

    if interior:
        bdry_perm = [1, 2, 0, 3]
    else:
        bdry_perm = [0, 3, 1, 2]

    return [org_bdry[i] for i in bdry_perm]


def perform_mutation(tangle, mut_type):
    """
    mutation axis conventions:
    0 : axis perpendicular to the plane
    1 : vertical axis of the plane
    2 : horizontal axis of the plane
    """

    if isinstance(mut_type, str):
        mut_type = ast.literal_eval(mut_type)

    if mut_type == 0:
        return tangle.rotate(2)
    elif mut_type == 1:
        return tangle.flip()
    else:
        assert mut_type == 2

        return tangle.rotate(1).flip().rotate(-1)
