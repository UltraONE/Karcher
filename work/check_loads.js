function loads({mass, force, gFactor, lever, gravityLever, offset, spacing, width, depth, mu, radius}) {
  const weight = mass * 9.81 * gFactor;
  const bending = force * lever / 1000 + weight * gravityLever / 1000;
  const twist = force * offset / 1000;
  return {
    totalForce: force + weight,
    bending,
    twist,
    contactForce: bending * 1000 / spacing,
    frictionNormal: twist * 1000 / (mu * radius),
    bendingStress: 6 * bending * 1000 / (width * depth ** 2)
  };
}

const base = {mass: .8, lever: 160, gravityLever: 80, spacing: 45, width: 24, depth: 12, mu: .2, radius: 15};
const cases = [
  {force: 10, gFactor: 1, offset: 30},
  {force: 20, gFactor: 1, offset: 70},
  {force: 40, gFactor: 3, offset: 140}
];
console.table(cases.map(example => loads({...base,...example})));
