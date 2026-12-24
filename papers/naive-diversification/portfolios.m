% Runs the authors' program dgu_static.m, which must be in the current folder with its data files, for the data sets
% named on the command line. Writes NAME.csv for each: a line per month and, for every rule of Table 3, its return above
% Treasury bills ("excess"), the share of wealth bought and sold when the month began ("traded") and the sum of
% its positions without their signs ("gross"). "mv with cash" is mv before its weights are divided by their sum.
1;

% ------------------------------------------ what MATLAB has and Octave 8 lacks or defines differently

function c = cov (x, y)
  if (nargin == 2)  % MATLAB gives the 2 x 2 matrix of two series
    x = [x(:), y(:)];
  elseif (isvector (x))
    x = x(:);
  end
  d = x - sum (x, 1) / rows (x);
  c = d' * d / (rows (x) - 1);
end

function x = quadprog (H, f, A, b, Aeq, beq, lower, upper, varargin)
  if (isempty (A))
    start = repmat (beq / columns (Aeq), columns (Aeq), 1);  % equal weights satisfy every constraint used here
    [x, ~, info] = qp (start, H, f(:), Aeq, beq, lower(:), upper(:));
  else
    [x, ~, info] = qp (zeros (rows (H), 1), H, f(:), [], [], lower(:), upper(:), -Inf (rows (A), 1), A, b(:));
  end
  if (info.info != 0)
    error ("quadprog: no solution found, code %d", info.info);
  end
end

function p = normcdf (x)
  p = 0.5 * erfc (-x / sqrt (2));
end

function s = nansum (x, varargin)
  x(isnan (x)) = 0;
  s = sum (x, varargin{:});
end

function pack ()
end

% ------------------------------------------------------------------------------------------ the portfolios

function s = traded (new, old)  % both with one column per month, before and after trading
  s = nansum (abs (new - old), 1);
end

function w = with_cash (x)
  w = [x; 1 - sum(x, 1)];
end

warning ("off", "all");
save_default_options ("-binary");
rules = {"1/N", "mv", "bs", "dm", "min", "vw", "mp", "mv-c", "bs-c", "min-c", "g-min-c", "mv-min", "ew-min", "mv with cash"};
one_percent = 3;  % position of the prior tightness of 1% per year among those the program tries for "dm"

arguments = argv ();
for k = 1:numel (arguments)
  program = arguments{k};
  evalc ("dgu_static (program, 'Rolling')");
  file = glob ("Results/*/out_M120_RollingWindow.mat"){1};
  s = load (file);
  delete (file);
  r = s.xrpRO;  w = s.pfRO;  h = s.pfBuyHoldRO;  % weights of the risky assets alone, as in the paper
  months = columns (r.ew);
  found = [r.ew; r.mv; r.bs; r.ps(1, :, one_percent); r.minv; r.oneasset(end, :); r.pm; r.mvCon; r.bsCon; r.minvCon; ...
           r.jm; r.kz; r.kz1N; s.xrp.mv; ...
           traded(w.ew, h.ew); traded(w.MV, h.MV); traded(w.BS, h.BS); ...
           traded(w.PS(:, :, 1, one_percent), h.PS(:, :, 1, one_percent)); traded(w.MinVar, h.MinVar); zeros(1, months); ...
           traded(w.PM, h.PM); traded(w.MVCon, h.MVCon); traded(w.BSCon, h.BSCon); traded(w.MinVarCon, h.MinVarCon); ...
           traded(w.JM, h.JM); traded(w.KZ, h.KZ); traded(w.KZ1N, h.KZ1N); ...
           traded(with_cash (s.pf.MV), with_cash (s.pfBuyHold.MV)); ...
           sum(abs (w.MV), 1); sum(abs (s.pf.MV), 1)];
  names = [strcat("excess|", rules), strcat("traded|", rules), {"gross|mv", "gross|mv with cash"}];
  out = fopen ([program ".csv"], "w");
  fprintf (out, "%s\n", strjoin (names, ","));
  fprintf (out, [strjoin(repmat ({"%.17g"}, 1, numel (names)), ",") "\n"], found);
  fclose (out);
end
