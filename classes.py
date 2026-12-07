class Microwave:
    def __init__(self):
        self.display = 0

        self.actions = {
            '*': lambda x: self._set(self.display * int(x)),
            '/': lambda x: self._set(self.display / int(x)),
            '->': lambda x, y: self._set(str(self.display).replace(x, y)),
            'oct': lambda: self._set(f"{self.display:o}"),
            'bksp': lambda: self._set(str(self.display)[:-1] if self.display > 9 else 0),
            '': lambda x: self._set(f'{self.display}{x}'),
        }

    def press_button(self, btn):
        btn = btn[1:-1]
        if '->' in btn:
            first, second = btn.split('->')
            self._execute('->', first, second)
        elif btn[0] in '*/':
            self._execute(btn[0], btn[1:])
        elif btn in {'oct', 'bksp'}:
            self._execute(btn)
        else:
            self._execute('', btn)

    def reset(self):
        self.display = 0

    def _execute(self, instruction, *args):
        self.actions[instruction](*args)

    def _set(self, new_display):
        self.display = int(new_display)