from black_red_tree import RedBlackTree


class CFSScheduler:

    def __init__(self):
        self.structure = RedBlackTree()

    def add_process(self, process):
        process_weight = (100 - process.priority) * (
            process.burst_time - process.remaining_time + 1)
        #print(f"{process.id} process weight {process_weight}")
        self.structure.insert(process_weight, process)

    def choose_process(self):
        if self.structure.root == self.structure.TNULL:
            return None
        return self.structure.minimum().data_entity

    def ran_process(self, process, finished, previous_time):

        delete_process_weight = (100 - process.priority) * (
            process.burst_time - previous_time + 1)

        #print(   f"{process.id} process weight to delete  {delete_process_weight}")
        self.structure.delete_node(delete_process_weight)
        if not finished:
            self.add_process(process)
