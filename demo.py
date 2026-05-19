from turinglab import SingleTapeTM

print("=== TM-1: Unary → Binary ===")
tm = SingleTapeTM.from_yaml('machines/unary_to_binary.yaml')
result = tm.run('111', max_steps=1000, verbose=True)
print('Sonuç:', result.accepted)
print('Şerit:', result.final_tape.strip('B'))

print()
print("=== TM-4: Parantez Denge ===")
tm2 = SingleTapeTM.from_yaml('machines/student_choice.yaml')
result2 = tm2.run('(()())', max_steps=1000, verbose=True)
print('Sonuç:', result2.accepted)