import plotly.express as px
def generate_chart(df,stats):
    return [px.line(df,x='date',y=['score','moving_average'],markers=True,title='일별 감정 점수 · 3회 이동평균',range_y=[0,5.3]),px.pie(names=stats['counts'].index,values=stats['counts'].values,title='감정 분포'),px.bar(x=stats['by_type'].index,y=stats['by_type'].values,title='사진 유형별 평균')]
