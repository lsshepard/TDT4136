from typing import Any
from queue import Queue


class CSP:
    def __init__(
        self,
        variables: list[str],
        domains: dict[str, set],
        edges: list[tuple[str, str]],
    ):
        """Constructs a CSP instance with the given variables, domains and edges.
        
        Parameters
        ----------
        variables : list[str]
            The variables for the CSP
        domains : dict[str, set]
            The domains of the variables
        edges : list[tuple[str, str]]
            Pairs of variables that must not be assigned the same value
        """
        self.variables = variables
        self.domains = domains

        # Binary constraints as a dictionary mapping variable pairs to a set of value pairs.
        #
        # To check if variable1=value1, variable2=value2 is in violation of a binary constraint:
        # if (
        #     (variable1, variable2) in self.binary_constraints and
        #     (value1, value2) not in self.binary_constraints[(variable1, variable2)]
        # ) or (
        #     (variable2, variable1) in self.binary_constraints and
        #     (value1, value2) not in self.binary_constraints[(variable2, variable1)]
        # ):
        #     Violates a binary constraint
        self.binary_constraints: dict[tuple[str, str], set] = {}
        for variable1, variable2 in edges:
            self.binary_constraints[(variable1, variable2)] = set()
            for value1 in self.domains[variable1]:
                for value2 in self.domains[variable2]:
                    if value1 != value2:
                        self.binary_constraints[(variable1, variable2)].add((value1, value2))
                        self.binary_constraints[(variable1, variable2)].add((value2, value1))

    def ac_3(self) -> bool:
        """Performs AC-3 on the CSP.
        Meant to be run prior to calling backtracking_search() to reduce the search for some problems.
        
        Returns
        -------
        bool
            False if a domain becomes empty, otherwise True
        """

        def revise(Xi, Xj):
            # remove arc inconsistent values for (Xi, Xj) from Xis domain

            to_remove = []
            for value_i in self.domains[Xi]:

                # check if any value in Xjs domain satisfies value_i
                arc_consistent_value = False
                for value_j in self.domains[Xj]:
                    if ( (Xi, Xj) in self.binary_constraints and (value_i, value_j) in self.binary_constraints[(Xi, Xj)]
                     or  (Xj, Xi) in self.binary_constraints and (value_j, value_i) in self.binary_constraints[(Xj, Xi)]
                    ):
                        # (value_i, value_j) is legal
                        arc_consistent_value = True

                if not arc_consistent_value: # track arc inconsistent values to remove
                    to_remove.append(value_i)
            
            # remove arc inconsistent values fro Xi domain
            if len(to_remove) > 0:
                for v in to_remove:
                    self.domains[Xi].remove(v)
                return True # inform caller of changes

            return False # inform caller that domain is unchanged

        queue = list(self.binary_constraints.keys()) # create queue of arcs to check
        for (a, b) in self.binary_constraints.keys():
            queue.append((b, a)) # each constraint should have an arc in each direction

        while len(queue) > 0:
            Xi, Xj = queue.pop() # next arc to check
            if revise(Xi, Xj): # revise Xis domain
                if len(self.domains[Xi]) == 0: return False # empty domain means that no solution exists
                for (a, b) in self.binary_constraints.keys(): # add neigbhouring arcs to queue to recheck after changes to Xi
                    if (a == Xi): queue.append((b, Xi))
                    elif (b == Xi): queue.append((a, Xi))

        return True # All domains are arc-consistent and non-empty

    def backtracking_search(self) -> None | dict[str, Any]:
        """Performs backtracking search on the CSP.
        
        Returns
        -------
        None | dict[str, Any]
            A solution if any exists, otherwise None
        """
        # vars for meta-data about search
        bt_call_count = 0
        bt_failure_count = 0

        def backtrack(assignment: dict[str, Any]):
            nonlocal bt_call_count
            nonlocal bt_failure_count
            bt_call_count += 1

            # Check if assignment is complete
            if set(assignment.keys()) == set(self.variables):
                # print('BT call count:', bt_call_count)
                # print('BT failure count:', bt_failure_count)
                return assignment

            # Assignment is incomplete, expand assignment nodes for the next variable
            var = self.select_unassigned_domain_variable(assignment)
            for value in self.order_domain_values(var, assignment):
                if self.value_is_consistent_with_assignment(var, value, assignment):
                    assignment[var] = value # try new assignment
                    result = backtrack(assignment)  # continue searching for solution with new assignment
                    if result != False: return result   # solution was found in successor of new assignment
                    del assignment[var] # no solution exists with the new assignment

            # no solution was found with the given assignment, return to parent node
            bt_failure_count += 1      
            return False

        return backtrack({})
    
    def select_unassigned_domain_variable(self, assignment):
        # select most constrained unassigned variable
        
        # deterministic order of unassigned variables
        unassigned_vars = [v for v in self.variables if v not in assignment]
        
        # count number of constraints for each var
        num_constraints = {}
        for var in unassigned_vars:
            num_constraints[var] = 0
            for assigned in assignment.keys():
                if (var, assigned) in self.binary_constraints or (assigned, var) in self.binary_constraints:
                    num_constraints[var] += 1

        # return most constrained unassigned var
        return max(num_constraints, key=num_constraints.get)

    def order_domain_values(self, var, assignment):
        return list(self.domains[var])
    
    def value_is_consistent_with_assignment(self, var1, value1, assignment):
        # check if var1=value1 is legal for the given assignment
        for var2, value2 in assignment.items():
            if (
                (var1, var2) in self.binary_constraints and
                (value1, value2) not in self.binary_constraints[(var1, var2)]
            ) or (
                (var2, var1) in self.binary_constraints and
                (value2, value1) not in self.binary_constraints[(var2, var1)]
            ):
                return False
        return True


def alldiff(variables: list[str]) -> list[tuple[str, str]]:
    """Returns a list of edges interconnecting all of the input variables
    
    Parameters
    ----------
    variables : list[str]
        The variables that all must be different

    Returns
    -------
    list[tuple[str, str]]
        List of edges in the form (a, b)
    """
    return [(variables[i], variables[j]) for i in range(len(variables) - 1) for j in range(i + 1, len(variables))]
