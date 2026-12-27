import {connect,fmt,label} from './data.js'
const models={
  xgboost:['XGBoost','Builds successive decision trees that correct the errors of earlier trees.'],
  lightgbm:['LightGBM','Grows the leaf that offers the biggest improvement at each step.'],
  catboost:['CatBoost','Combines many shallow trees to learn interactions between inputs.'],
  hist_gb:['Histogram boosting','Groups continuous values into bins before looking for useful splits.'],
  extra_trees:['ExtraTrees','Averages predictions from trees with randomized splitting thresholds.'],
  res_mlp:['Residual network','Scales the inputs and passes them through three residual blocks. Its activation and output transformation are reconstructed.']
}
connect((d,out)=>{
  const f=d.forecast
  const entries=Object.entries(f.members)
  const max=Math.max(...entries.map(([,v])=>v),1)
  out.innerHTML=`<section class="pipeline">
   <div><div class="label">01 / Read the basin</div><h3>${label(d.sites[0].name)}</h3>
   <p>Each day adds river discharge, rain, snowfall, solar radiation, air temperature and surface soil moisture. We use 45 completed days.</p>
   <div class="label">02 / Build ${f.feature_count} inputs</div>
   <h3>${fmt(f.change)} m³/s</h3>
   <p>The last day’s change in flow. Its day-to-day acceleration is ${fmt(f.acceleration)} m³/s per day squared. These differences describe discharge, not water speed.</p>
   <p>Rain over the basin averaged an estimated ${fmt(f.basin_rain)} mm. The soil index reached ${fmt(f.saturation)}% of its training range.</p></div>
   <div class="members"><div class="label">03 / Six estimates · m³/s</div>
   <p>Open a model to see how it works.</p>
   ${entries.map(([k,v])=>`<details><summary>${models[k][0]}<strong>${fmt(v)}</strong>
    <span style="width:${Math.max(0,v/max*100)}%"></span></summary><p>${models[k][1]}</p>
    <p>Ridge coefficient · ${f.weights[k].toFixed(4)}<br>Weighted contribution · ${fmt(f.weights[k]*v)} m³/s</p></details>`).join('')}
   </div></section>
   <div class="ridge"><div><div class="label">04 / Ridge regression</div>
   <h2>${fmt(f.discharge)} <small>m³/s</small></h2></div>
   <div><p>Multiply each estimate by its coefficient, add those contributions and apply the intercept of ${fmt(f.intercept)} m³/s. The bars show discharge estimates. Two separate models estimate the lower and upper quantiles.</p>
   <p>The original training code is missing. Treat the reconstructed stack and its interval as research outputs.</p>
   <a href="./forecast.html">Explore the range →</a></div></div>`
})
