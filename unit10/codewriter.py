class CodeWriter:
    def __init__(self, outfile):
        self._o = outfile 
        self._class = ""
        self._var_table = []

    def w(self, *code):
        for c in code:
            self._o.write(c)
            self._o.write('\n')

    def write_push(self, segment, n):
        self.w(f"push {segment} {n}")
        
    def write_pop(self, segment, n):
        self.w(f"pop {segment} {n}")

